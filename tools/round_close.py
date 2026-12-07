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
import contextvars
import fnmatch
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager, redirect_stdout, suppress
from dataclasses import dataclass, replace
from datetime import datetime
from functools import lru_cache, partial
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import (
    attempt_identity,
    context_packet,
    implementation_authorship,
    lifecycle_paths,
    report_preflight,
)
from tools.durable_projection import SEVERITY_ABBREVIATIONS, SEVERITY_CELL_RE
from tools.lifecycle_paths import (
    LifecycleRef,
    PhysicalPath,
    canonical_ref as canonical_ref,
)
from tools.pre_admission_report import (
    pre_admission_blocked_report_errors,
    selects_pre_admission_blocked_form,
)
from tools.protected_runtime_record import validate_record_bytes
from tools.reader_dependencies import checked_dependencies
from tools.refusal_route import handover_step, next_step, untail
from tools.worker_terminal_record import CommittedReport, read_scope, scoped_read

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
FULL_SHA = re.compile(r"[0-9a-f]{40}\Z")
#: One `finding_guard.py open` row: the ref is the backticked fourth cell.
OPEN_ROW = re.compile(r"\|[^|]+\|[^|]+\|[^|]+\|\s*`([^`|]+)`\s*\|[^|]+\|")
LEDGER_HEADER = "| Iter |"
STAGE_HEADER = "| Lifecycle (guide) |"
STAGE_COLUMNS = ("Lifecycle (guide)", "impl", "impl-verify", "outcome-review")
# The durable receipt is the one-line status member of the rendered display. A
# narrative Progress cell may contain the same numbers but cannot satisfy this shape.
PROGRESS_STATUS_LINE = re.compile(r"\*\*ELI5:\*\* \S.*")
CYCLE_PLAN_LINE = re.compile(r"^\*\*Cycle plan:\*\* `([^`]+)`$", re.MULTILINE)
_PROSPECTIVE_GUIDE: contextvars.ContextVar[tuple[str, str] | None] = (
    contextvars.ContextVar("round_close_prospective_guide", default=None)
)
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
#: `integrate --wave N`'s default owner, `orchestrator:integration-w{N}-<12 hex>`:
#: one per captured commit and wave, so repeated runs and multi-wave rounds merge
#: into one admission without repeating an owner across collections.
WAVE_INTEGRATION_OWNER = re.compile(
    rf"{re.escape(INTEGRATION_CAPTURE_OWNER)}-w\d+-[0-9a-f]{{12}}"
)
COMMIT_INTEGRATION_OWNER = re.compile(
    rf"{re.escape(INTEGRATION_CAPTURE_OWNER)}-[0-9a-f]{{12}}"
)
FINAL_INTEGRATION_OWNER = re.compile(r"orchestrator:integration-final-[0-9a-f]{12}")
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

#: The lawful next steps a refusal's `Next:` names (`tools/refusal_route.py`,
#: `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`), spelled
#: as the skills spell them; each `<...>` is the caller's own value.
_TOOL = "python3 <resolved-toolkit>/tools/round_close.py"
_DISPATCH = "python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py"
NEXT_FULL_SHA = "git -C <target> rev-parse --verify <revision>^{commit}"
NEXT_UNSHALLOW = "git -C <target> fetch --unshallow"
NEXT_COMMIT = f"{_DISPATCH} --root <target> --path <path> --execute --then-commit"
NEXT_INTEGRATE = (
    f"{_TOOL} integrate --root <target> --base <wave base> --writer <writer sha> "
    "--message-file <message> --capture-output <capture.json>"
)
NEXT_INTEGRATE_WAVE = f"{NEXT_INTEGRATE} --wave <positive wave number>"
NEXT_COMMIT_THEN_INTEGRATE = f"{NEXT_COMMIT}, then {NEXT_INTEGRATE}"
#: The working route for an integrator's pending bytes (`OP-07`, E-14): a gap
#: commit before the picks, adopted path by path at `launch-verify`.
NEXT_GAP_COMMIT = (
    f"commit them as one gap commit <sha7> with {_DISPATCH} --root <target> "
    "--commit-index --message-file <message>, re-run integrate, and adopt each path P "
    "at python3 <resolved-toolkit>/tools/wave_driver.py launch-verify with "
    "--integration-path P --integration-repair 'P=… <sha7>'"
)
NEXT_REPORT = (
    f"{_TOOL} report --root <target> --guide <guide> --facts <facts.json> "
    "--output <report> --message-file <message> --capture-base <sha> "
    "--capture-output <capture.json>"
)
NEXT_REPORT_OWNER = f"{NEXT_REPORT} --capture-owner {REPORT_CAPTURE_OWNER}"
NEXT_REPORT_SKILL = f"{NEXT_REPORT} --skill <resolved-toolkit>/start-impl/SKILL.md"
NEXT_REPORT_DRAFTER = (
    f"{_TOOL} report-author --role drafter --resolution <route.json> "
    "--native <native.json>"
)
NEXT_REPORT_SIGNER = (
    f"{_TOOL} report-author --role signer --resolution <route.json> "
    "--native <native.json> --root <target> --draft <draft> "
    "--artifact-path <uncommitted report> --decisions <decisions.json> "
    "--required-readings <readings.json>"
)
NEXT_PREFLIGHT_VERIFICATION = (
    f"{_TOOL} preflight --root <target> --draft <verification draft> "
    "--artifact-path <verification report> --role verification"
)
NEXT_BEFORE_VERIFIER = (
    f"{_TOOL} preflight --root <target> --draft <implementation report> "
    "--artifact-path <implementation report> --role implementation "
    "--before-verifier <readiness.json>"
)
NEXT_PACKAGE = (
    f"{_TOOL} package-preflight --root <target> --facts <facts.json> "
    "--ledger <ledger> --stages <stages>"
)
NEXT_LEDGER_INIT = f"{_TOOL} ledger-init --root <target> --facts <facts.json>"
NEXT_COST_PREDECESSOR = f"{NEXT_LEDGER_INIT} --cost-predecessor <ledger>@<full sha>"
NEXT_STAGE_ROW = (
    f"{_TOOL} stage-row --stages <stages> --guide <guide> --impl <status> "
    "--impl-verify <status> --outcome-review <status>"
)
NEXT_OBSERVE = (
    f"{_TOOL} observe --root <target> --ledger <ledger> --iter <n> "
    "--delivery-round <round> --phase <phase> --guide <guide> --round-cost <cost> "
    "--progress-render --gate <gate> --terminator <terminator> --previous <snapshot>"
)
NEXT_CORRECT_OBSERVATION = (
    f"{_TOOL} correct-observation --root <target> --ledger <ledger> --guide <guide> "
    "--verification <verification report> --iter <n> --reason <reason>"
)
NEXT_RETAIN = (
    f"{_TOOL} retain --root <target> --round <round> --from <records> --file <name>"
)
NEXT_RESUME = (
    f"{_TOOL} resume --root <target> --guide <guide> "
    "--verification <verification report> --ledger <ledger>"
)
NEXT_RESUME_OUTCOME = (
    f"{NEXT_RESUME} --outcome <closing report> --outcome-accounting <accounting.json>"
)
NEXT_TERMINAL = f"{_TOOL} terminal --context <launch-context.json>"
NEXT_CORRECT_HEAD = (
    f"{_TOOL} correct-head --root <target> --report <implementation report> "
    "--output <same-guide report with a later stamp>"
)
NEXT_CORRECT_SUPPLEMENT = (
    f"{_TOOL} correct-supplement --root <target> --report <implementation report> "
    "--supplement <supplement> --output <same-guide report with a later stamp>"
)
NEXT_CORRECT_SOURCE = (
    f"{_TOOL} correct-source --root <target> --report <verification report> "
    "--output <same-guide verification with a later stamp>"
)
NEXT_IMPL_VERIFY = "/impl-verify <guide> <implementation report>"
NEXT_PLAN_ADMISSION = (
    "python3 <resolved-toolkit>/tools/round_evidence.py plan-admission "
    "--guide <guide> --root <target> --wave <wave>"
)
NEXT_START_IMPL = "/start-impl <guide>"
#: A BLOCKED handover's own routes (`HandoverRoute`), each ending with the
#: caller's exact command; `<act>` is the act the operator commits or picks.
NEXT_BUDGET_AMENDMENT = (
    "commit the operator's budget amendment of the Goal's and parent plan's "
    "Round bound (references/package-intake.md), then {command}"
)
NEXT_GLOBAL_GATE_ACT = (
    "commit one approved Global-gate resumption act binding {report} "
    "(tools/global_gate_resumption.py), then {command} --global-gate-resumption <act>"
)
NEXT_GLOBAL_GATE_PICK = (
    "the operator picks one of the approved Global-gate resumption acts binding "
    "{report} ({acts}), then {command} --global-gate-resumption <act>"
)


class RoundCloseError(ValueError):
    """One step of the round's close cannot be established from its own inputs."""


def canonical_json(value: object) -> str:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        + "\n"
    )


def step_route(detail: str, rerun: str | None) -> tuple[str, str | None]:
    """A refusal's detail without its own tail, and the route that refusal names.

    A step or inner refusal that names its own `Next:` keeps it, once; one that
    names none takes ``rerun``, for a step the step itself run alone (`OP-03`).
    """

    untailed, route = untail(detail)
    return (detail, rerun) if untailed == detail else (untailed, route)


def run_step(step: str, argv: Sequence[str], *, cwd: Path | None = None) -> str:
    """Run one step as its own command and read its own exit status.

    A compound command's status says nothing about the step inside it, so every
    caller passes an exact argument vector here and gets either that step's stdout
    or a refusal naming the step, its exit code and its stderr. Its `Next:` is the
    step's own, else the step itself run alone.
    """

    result = subprocess.run(
        list(argv),
        cwd=None if cwd is None else str(cwd),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        detail, route = step_route(
            (result.stderr or result.stdout).strip(), shlex.join(argv)
        )
        raise RoundCloseError(
            f"{step}: exit {result.returncode}: {detail}; {next_step(route)}"
        )
    return result.stdout


def _read_step(
    step: str, argv: Sequence[str], *, strip: bool = True, objects: bool = False
) -> str:
    """Read Git evidence without starting a round workflow step.

    ``objects`` says every revision in ``argv`` is a full SHA, so an open read
    scope may answer it again (`worker_terminal_record.scoped_read`).
    """

    def read() -> subprocess.CompletedProcess[str]:
        return subprocess.run(list(argv), capture_output=True, text=True, check=False)

    result = scoped_read(("text", *argv), read, _succeeded) if objects else read()
    if result.returncode:
        detail, route = step_route(
            (result.stderr or result.stdout).strip(), shlex.join(argv)
        )
        raise RoundCloseError(
            f"{step}: exit {result.returncode}: {detail}; {next_step(route)}"
        )
    return result.stdout.strip() if strip else result.stdout


def _read_git(root: Path, step: str, *arguments: str, objects: bool = False) -> str:
    return _read_step(step, ["git", "-C", str(root), *arguments], objects=objects)


def _succeeded(result: subprocess.CompletedProcess[Any]) -> bool:
    return result.returncode == 0


def _full_shas(*revisions: str) -> bool:
    return all(FULL_SHA.fullmatch(revision) for revision in revisions)


def git(root: Path, step: str, *arguments: str) -> str:
    return run_step(step, ["git", "-C", str(root), *arguments]).strip()


def _python() -> str:
    return sys.executable


def _require_sha(value: str, *, label: str) -> str:
    if FULL_SHA.fullmatch(value) is None:
        raise RoundCloseError(
            f"{label} must be one full lowercase commit SHA; {next_step(NEXT_FULL_SHA)}"
        )
    return value


def integration_capture_owner_for_commit(
    commit: str, *, wave: int | None = None
) -> str:
    _require_sha(commit, label="integration capture owner commit")
    wave_suffix = f"-w{wave}" if wave is not None else ""
    return f"{INTEGRATION_CAPTURE_OWNER}{wave_suffix}-{commit[:12]}"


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
            f"; {next_step(NEXT_REPORT_OWNER)}"
        )
    if (
        value == INTEGRATION_CAPTURE_OWNER
        or COMMIT_INTEGRATION_OWNER.fullmatch(value)
        or WAVE_INTEGRATION_OWNER.fullmatch(value)
        or FINAL_INTEGRATION_OWNER.fullmatch(value)
    ):
        raise RoundCloseError(
            f"report --capture-owner {value!r} is the wave's integration owner; a "
            "round takes both captures and one collection admits one receipt per "
            f"owner, so the report's owner must differ (default {REPORT_CAPTURE_OWNER!r})"
            f"; {next_step(NEXT_REPORT_OWNER)}"
        )
    return value


def _is_ancestor(root: Path, commit: str, head: str) -> bool:
    argv = ["git", "-C", str(root), "merge-base", "--is-ancestor", commit, head]

    def read() -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(argv, capture_output=True, check=False)

    result = (
        scoped_read(("bytes", *argv), read, lambda done: done.returncode in {0, 1})
        if _full_shas(commit, head)
        else read()
    )
    if result.returncode not in {0, 1}:
        raise RoundCloseError(
            "integrate/ancestry: exit "
            f"{result.returncode}: {result.stderr.decode(errors='replace').strip()}"
            f"; {next_step(shlex.join(argv))}"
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
    ``done`` instead of picking it twice. A record-only commit has no patch id,
    so it is always ``+``; it carries no bytes to apply and is ignored (`OP-22`).
    """

    lines = [
        line
        for line in git(
            root, "integrate/applied", "cherry", head, writer, f"{writer}^"
        ).splitlines()
        if line.strip()
    ]
    return all(
        line.startswith("-") or _record_only(root, line[2:].strip()) for line in lines
    )


def _record_only(root: Path, commit: str) -> bool:
    """True when ``commit``'s tree is its only parent's: it carries no bytes."""

    fields = git(root, "integrate/record-only", "log", "-1", "--format=%T %P", commit)
    tree, *parents = fields.split()
    return len(parents) == 1 and tree == git(
        root, "integrate/record-only", "rev-parse", f"{parents[0]}^{{tree}}"
    )


#: A cycle register's name after its plan's stem: `-{record}-YYYYMMDD-HHMM.md`
#: (`references/continuous-mode.md` → `## Durable run state`).
CYCLE_RECORD_SUFFIX = re.compile(r"-[a-z]+(?:-[a-z]+)*-\d{8}-\d{4}\.md")


def _rows_appended(before: str, after: str) -> bool:
    """True when ``after`` is ``before`` plus whole rows after its last table row."""

    old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
    table = [index for index, line in enumerate(old) if line.startswith("|")]
    if not table or len(new) <= len(old) or not old[table[-1]].endswith("\n"):
        return False
    cut, width = table[-1] + 1, old[table[-1]].count("|")
    added = new[cut : cut + len(new) - len(old)]
    return (
        new[:cut] == old[:cut]
        and new[cut + len(added) :] == old[cut:]
        and all(
            line.startswith("|")
            and line.endswith("\n")
            and line.count("|") == width
            and set(line.strip()) - set("|-: ")
            for line in added
        )
    )


def _appended_registers(root: Path) -> list[str]:
    """The cycle's own registers whose only change is appended rows (`OP-18`).

    Continuous mode writes a decision or failure row when it is observed, which is
    mid-wave. A register qualifies when it sits directly under `docs/cycle-state/`,
    its committed bytes name a `**Cycle plan:**` whose stem names the file, its
    index holds either its committed or its working bytes, and its working bytes
    are the committed ones plus whole rows appended after the last table row.
    """

    admitted = []
    for path in git(
        root,
        "integrate/registers",
        "diff",
        "--name-only",
        "--no-renames",
        "--diff-filter=M",
        "HEAD",
        "--",
        CYCLE_STATE_ROOT.as_posix(),
    ).splitlines():
        name = PurePosixPath(path)
        if name.parent != PurePosixPath(CYCLE_STATE_ROOT.as_posix()):
            continue
        if name.suffix != ".md" or (root / path).is_symlink():
            continue
        committed, indexed = (
            run_step("integrate/registers", ["git", "-C", str(root), "show", spec])
            for spec in (f"HEAD:{path}", f":{path}")
        )
        current = (root / path).read_text(encoding="utf-8")
        plan = CYCLE_PLAN_LINE.search(committed)
        stem = Path(plan.group(1)).stem if plan else None
        if (
            stem is not None
            and name.name.startswith(stem)
            and CYCLE_RECORD_SUFFIX.fullmatch(name.name[len(stem) :])
            and indexed in {committed, current}
            and _rows_appended(committed, current)
        ):
            admitted.append(path)
    return admitted


@contextmanager
def _suspended(
    root: Path, records: Sequence[str], writers: Sequence[str]
) -> Iterator[None]:
    """Hold pending register and integration paths through writer picks.

    Rows appended to the cycle's own registers (`OP-18`): no writer commit
    touches one, its bytes are unchanged across the picks, and it is restaged
    afterwards. A cost reservation is already committed in the wave base.
    """

    if not records:
        yield
        return
    for writer in writers:
        touched = set(records) & set(
            git(
                root,
                "integrate/records",
                "diff-tree",
                "--no-commit-id",
                "--name-only",
                "-r",
                writer,
            ).splitlines()
        )
        if touched:
            raise RoundCloseError(
                f"integrate/records: writer {writer} touches the pending record "
                + ", ".join(sorted(touched))
                + f"; {next_step(NEXT_COMMIT_THEN_INTEGRATE)}"
            )
    snapshots = {
        path: (root / path).read_bytes() if (root / path).exists() else None
        for path in records
    }
    git(root, "integrate/records", "add", "--", *records)
    git(root, "integrate/records", "restore", "--staged", "--", *records)
    try:
        yield
    finally:
        changed = sorted(
            path
            for path, data in snapshots.items()
            if ((root / path).read_bytes() if (root / path).exists() else None) != data
        )
        if changed:
            raise RoundCloseError(
                "integrate/records: pending record bytes changed during integration: "
                + ", ".join(changed)
                + f"; {next_step(NEXT_INTEGRATE)}"
            )
        git(root, "integrate/records", "add", "--", *records)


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
            raise RoundCloseError(
                f"{step}: {path} already exists"
                f"; {next_step(f'{step} naming an output path that does not exist yet')}"
            ) from error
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
    wave: int | None = None,
    integration_paths: Sequence[str] = (),
) -> dict[str, Any]:
    """Cherry-pick the writers in order, commit the integrator, take its capture.

    The primary checkout must still contain the wave base before the first pick, so
    unrelated commits can be preserved while a writer's bytes are integrated. The
    picks run on a clean checkout, then the integrator's pending paths are restaged.
    Only reserved cost rows, rows appended to the cycle's own registers, and declared
    integration paths may stay pending. A writer whose patch HEAD already carries,
    and an integration commit whose index is empty, are both
    reported ``done`` instead of repeated — which is what makes the two passes of an
    ordinary round idempotent — and a record-only writer commit, which carries no
    bytes, is reported without a pick. With ``wave`` and the default owner, the
    capture owner includes the wave and the commit it captures.
    """

    root = root.resolve()
    _require_sha(base, label="integrate --base")
    for writer in writers:
        _require_sha(writer, label="integrate --writer")
    if wave is not None and wave < 1:
        raise RoundCloseError(
            "integrate --wave must be a positive wave number"
            f"; {next_step(NEXT_INTEGRATE_WAVE)}"
        )
    head = git(root, "integrate/head", "rev-parse", "HEAD")
    steps: list[dict[str, Any]] = []
    record_only = {writer for writer in writers if _record_only(root, writer)}
    pending = [
        writer
        for writer in writers
        if writer not in record_only and not _already_applied(root, writer, head)
    ]
    if not _is_ancestor(root, base, head):
        raise RoundCloseError(
            f"integrate/base: HEAD {head} does not contain the wave base {base}"
            f"; {next_step(NEXT_INTEGRATE)}"
        )
    records: list[str] = []
    integration_pending: list[str] = []
    if git(root, "integrate/status", "status", "--porcelain"):
        from tools.worker_terminal_record import git_changed_paths

        changed_paths = git_changed_paths(root, "HEAD")
        integration_pending = [
            path for path in integration_paths if path in changed_paths
        ]
        if pending:
            registers = _appended_registers(root)
            unrelated = changed_paths - set(registers) - set(integration_paths)
            if unrelated:
                allowed_pending = (
                    "rows appended to the cycle's own registers"
                    if not integration_paths
                    else "rows appended to the cycle's own registers or declared integration paths"
                )
                raise RoundCloseError(
                    f"integrate/dirty: only {allowed_pending} may be pending while "
                    "writer commits are picked ("
                    + ", ".join(sorted(unrelated))
                    + f"); {next_step(NEXT_GAP_COMMIT)}"
                )
            records = list(dict.fromkeys([*registers, *integration_pending]))
        elif integration_pending:
            git(root, "integrate/paths", "add", "--", *integration_pending)
    with _suspended(root, records, pending):
        for writer in writers:
            if writer in record_only or writer not in pending:
                state = "empty (record-only)" if writer in record_only else "done"
                steps.append({"step": "cherry-pick", "writer": writer, "state": state})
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
            # The integrator's bytes take the dispatcher's checked verbatim route:
            # the index it commits is the index it declares, hooks are disabled
            # structurally rather than by `--no-verify`, and `hooks/pre-commit`,
            # which refuses an ordinary source commit, is never reached (OP-02).
            run_step(
                "integrate/commit",
                [
                    _python(),
                    str(TOOLKIT_ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                    "--root",
                    str(root),
                    "--commit-index",
                    "--message-file",
                    str(message_file.resolve()),
                ],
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
                f"; {next_step(f'git -C {root} diff --cached --quiet')}"
            )
    capture: dict[str, Any] | None = None
    if capture_output is not None:
        if capture_output.exists():
            steps.append({"step": "integration-capture", "state": "done"})
        else:
            capture_head = git(root, "integrate/capture head", "rev-parse", "HEAD")
            if capture_owner == INTEGRATION_CAPTURE_OWNER:
                capture_owner = integration_capture_owner_for_commit(
                    capture_head, wave=wave
                )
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
            f"; {next_step(NEXT_REPORT_SKILL)}"
        ) from error
    body = text[start + len("```markdown\n") :]
    try:
        return body[: body.index("\n```")]
    except ValueError as error:
        raise RoundCloseError(
            f"report/template: {skill}'s report template is unterminated"
            f"; {next_step(NEXT_REPORT_SKILL)}"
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
        raise RoundCloseError(
            "report/facts: `summary` must be an object of labels"
            f"; {next_step(NEXT_REPORT)}"
        )
    missing = [label for label in labels if label not in summary]
    if missing:
        raise RoundCloseError(
            f"report/facts: no value for {', '.join(missing)}; {next_step(NEXT_REPORT)}"
        )
    unknown = sorted(set(summary) - set(labels))
    if unknown:
        raise RoundCloseError(
            f"report/facts: {', '.join(unknown)} names no template label"
            f"; {next_step(NEXT_REPORT)}"
        )
    cards = facts.get("cards")
    if not isinstance(cards, list) or not cards:
        raise RoundCloseError(
            f"report/facts: `cards` must be a non-empty list; {next_step(NEXT_REPORT)}"
        )
    carried = guide_cards(guide)
    scope_files = guide_scope_files(guide.read_text(encoding="utf-8"))
    rows: list[str] = []
    for entry in cards:
        card = str(entry["card"])
        identity = card.rpartition("#")[2]
        if identity not in carried:
            raise RoundCloseError(
                f"report/cards: {card} names a card {guide} does not carry"
                f"; {next_step(NEXT_REPORT)}"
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
                    f"; {next_step(NEXT_REPORT)}"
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
                f"; {next_step(NEXT_REPORT)}"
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
                f"; {next_step(NEXT_REPORT)}"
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
                    f"; {next_step(NEXT_REPORT)}"
                )
        rows.append(f"| `{card}` | {entry['outcome']} | {evidence} |")
    bodies = facts.get("sections")
    if not isinstance(bodies, dict):
        raise RoundCloseError(
            "report/facts: `sections` must be an object of headings"
            f"; {next_step(NEXT_REPORT)}"
        )
    absent = [heading for heading in sections if heading not in bodies]
    if absent:
        raise RoundCloseError(
            f"report/facts: no body for {', '.join(absent)}; {next_step(NEXT_REPORT)}"
        )
    stray = sorted(set(bodies) - set(sections))
    if stray:
        raise RoundCloseError(
            f"report/facts: {', '.join(stray)} names no template section"
            f"; {next_step(NEXT_REPORT)}"
        )
    lines = [
        f"# Implementation Report — {facts['title']}",
        "",
        f"**Delivery round:** {facts['delivery_round']}",
        f"**Source:** {facts['source']}",
        "",
        "## Summary",
    ]
    resumption = facts.get("global_gate_resumption")
    if resumption is not None:
        if not isinstance(resumption, str) or not resumption.strip():
            raise RoundCloseError(
                "report/facts: `global_gate_resumption` must be a non-empty reference"
                f"; {next_step(NEXT_REPORT)}"
            )
        lines.insert(4, f"**Global-gate resumption:** `{resumption}`")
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
    template_lines = template.splitlines()
    card_walk_template = _table_header_rows(
        _section_body_lines(template_lines, CARD_WALK_HEADING)
    )
    for heading in sections:
        body = str(bodies[heading]).rstrip("\n")
        if heading == CARD_WALK_HEADING[3:] and card_walk_template:
            expected_header = card_walk_template[0]
            if expected_header[0] not in {
                header for header, _ in _table_header_rows(body.splitlines())
            }:
                table_body = list(expected_header)
                if body:
                    table_body.extend(["", body])
                body = "\n".join(table_body)
        lines.extend(["", f"## {heading}", "", body])
    rendered = "\n".join(lines).rstrip("\n") + "\n"
    if "authorship" in facts:
        rendered = implementation_authorship.embed(rendered, facts["authorship"])
    return rendered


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


def _table_header_rows(lines: Sequence[str]) -> list[tuple[str, str]]:
    """Return table header and delimiter lines from a section body."""

    tables = []
    for index, line in enumerate(lines[:-1]):
        header = line.strip()
        delimiter = lines[index + 1].strip()
        if (
            header.startswith("|")
            and delimiter.startswith("|")
            and "-" in delimiter
            and all(character in "|-: " for character in delimiter)
        ):
            tables.append((header, delimiter))
    return tables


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

    wanted_tables = _table_header_rows(
        _section_body_lines(template_lines, CARD_WALK_HEADING)
    )
    got_tables = _table_header_rows(
        _section_body_lines(rendered_lines, CARD_WALK_HEADING)
    )
    if wanted_tables:
        wanted_header = wanted_tables[0][0]
        for got_header, _ in got_tables:
            if got_header != wanted_header:
                raise RoundCloseError(
                    f"report/facts: `{CARD_WALK_HEADING}` header {got_header!r} must "
                    f"match the template's own {wanted_header!r}"
                    f"; {next_step(NEXT_REPORT)}"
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
                    f"; {next_step(NEXT_REPORT)}"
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
    guide: Path | None,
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
        raise RoundCloseError(
            f"report/message-file: {message_file} does not exist"
            f"; {next_step(NEXT_REPORT)}"
        )
    if not output.resolve().is_relative_to(root):
        raise RoundCloseError(
            f"report/write: {output} lies outside {root}; {next_step(NEXT_REPORT)}"
        )
    relative = output.resolve().relative_to(root).as_posix()
    facts = json.loads(facts_file.read_text(encoding="utf-8"))
    if facts.get("schema") == report_preflight.SCHEMA:
        rendered = report_preflight.render_draft(
            facts, artifact_path=relative, root=root
        )
    else:
        if guide is None:
            raise RoundCloseError(
                "report/guide: v1 implementation facts need --guide"
                f"; {next_step(NEXT_REPORT)}"
            )
        template = report_template(skill)
        rendered = render_report(template, guide, facts)
        validate_facts_shapes(template, rendered)
        errors = report_preflight.draft_errors(
            rendered, artifact_path=relative, role="implementation", root=root
        )
        if errors:
            detail, route = untail(errors, NEXT_REPORT)
            raise RoundCloseError(f"report/preflight: {detail}; {next_step(route)}")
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
    report_role = (
        facts.get("role")
        if facts.get("schema") == report_preflight.SCHEMA
        else "implementation"
    )
    if report_role == "implementation":
        errors = implementation_authorship.errors(rendered, recheck_native=True)
        if errors:
            raise RoundCloseError(
                "report/authorship: "
                + "; ".join(errors)
                + f"; {next_step(NEXT_REPORT)}"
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
    except RoundCloseError as error:
        _restore_refused_write(root, relative, output)
        # The refused report is removed, so its gate is retried through `report`.
        detail, _ = step_route(str(error), NEXT_REPORT)
        raise RoundCloseError(f"{detail}; {next_step(NEXT_REPORT)}") from error
    return {
        "schema": "round-close-report-v1",
        "guide": str(guide),
        "report": relative,
        "cards": [str(entry["card"]) for entry in facts.get("cards", [])],
        "committed_head": gate.strip().splitlines()[-1] if gate.strip() else None,
        "capture_owner": capture_owner,
        "capture_owner_forwarded": bool(forwarded),
        "capture_owner_effective": (
            capture_owner if forwarded else INTEGRATION_CAPTURE_OWNER
        ),
    }


def report_author(
    *,
    role: str,
    resolution: Path,
    native: Path,
    root: Path,
    draft: Path | None = None,
    artifact_path: str | None = None,
    decisions: Path | None = None,
    required_readings: Path | None = None,
) -> dict[str, Any]:
    """Record native authorship; only the signer admits and binds report decisions.

    The signer also requires every attempted card's readings in the draft
    (`OP-26`), the check readiness would otherwise first run on immutable bytes.
    """
    # A signer's floor follows its draft's own card outcomes (the single-author class);
    # an unreadable outcome map is refused here, naming the --draft it read.
    floor_report: str | None = None
    if role == "signer" and draft is not None:
        floor_report = draft.read_text(encoding="utf-8")
        try:
            implementation_authorship.card_outcomes(floor_report)
        except implementation_authorship.AuthorshipError as error:
            detail, route = untail(error, NEXT_REPORT_SIGNER)
            raise RoundCloseError(
                f"report/preflight: {draft}: {detail}; {next_step(route)}"
            ) from error
    resolution_data = json.loads(resolution.read_text())
    if (
        isinstance(resolution_data, Mapping)
        and resolution_data.get("schema") == "report-kit-route-v1"
    ):
        resolution_data = resolution_data["route"]
    author = implementation_authorship.record_author(
        role, resolution_data, native, report=floor_report
    )
    if role == "drafter":
        if any(
            value is not None
            for value in (draft, artifact_path, decisions, required_readings)
        ):
            raise RoundCloseError(
                "REPORT_UNSIGNED_DECISIONS: drafter records no final decisions"
                f"; {next_step(NEXT_REPORT_DRAFTER)}"
            )
        return {"schema": implementation_authorship.SCHEMA, "drafter": author}
    if draft is None or artifact_path is None or decisions is None:
        raise RoundCloseError(
            "REPORT_SIGNER_DECISIONS: signer needs draft, artifact-path and decisions"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        )
    if required_readings is None:
        raise RoundCloseError(
            "REPORT_SIGNER_READINGS: signer needs --required-readings, the readings "
            "JSON list readiness takes (an empty list states no obligations)"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        )
    root = root.resolve()
    target = root / artifact_path
    if target.is_symlink() or not target.resolve().is_relative_to(root):
        raise RoundCloseError(
            "report/sign: artifact path is not contained in root"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        )
    text = draft.read_text(encoding="utf-8")
    errors = (
        report_preflight.draft_errors(
            text, artifact_path=artifact_path, role="implementation", root=root
        )
        + implementation_authorship.errors(
            text, require_signer=False, recheck_native=True
        )
        + report_preflight.required_readings_errors(
            text,
            artifact_path=artifact_path,
            required=json.loads(required_readings.read_text(encoding="utf-8")),
        )
    )
    if errors:
        detail, route = untail(errors, NEXT_REPORT_SIGNER)
        raise RoundCloseError(f"report/preflight: {detail}; {next_step(route)}")
    try:
        lifecycle_paths.committed_physical_path(root, "HEAD", artifact_path)
    except lifecycle_paths.AbsentArtifact:
        pass
    except lifecycle_paths.AmbiguousArtifact as error:
        raise RoundCloseError(
            "report/sign: cannot sign or edit an immutable report"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        ) from error
    except lifecycle_paths.GitReadFailed:
        pass
    else:
        raise RoundCloseError(
            "report/sign: cannot sign or edit an immutable report"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        )
    created = not target.exists()
    if not created and target.read_text(encoding="utf-8") != text:
        raise RoundCloseError(
            "report/sign: target differs from the draft"
            f"; {next_step(NEXT_REPORT_SIGNER)}"
        )
    if created:
        _write_exclusive(target, text, step="report/sign-draft")
    try:
        # Check the exact candidate in the repository, not a detached scratch copy.
        run_step(
            "report/finding-guard",
            [
                _python(),
                str(TOOLKIT_ROOT / "references/finding_guard.py"),
                "check",
                "--root",
                str(root),
                "--base",
                "HEAD",
            ],
        )
    finally:
        if created:
            target.unlink()
    admission = {
        "head": git(root, "report/sign-head", "rev-parse", "HEAD").strip(),
        "preflight": 0,
        "finding_guard": 0,
        "report_sha256": implementation_authorship.content_digest(text),
    }
    rendered = implementation_authorship.sign(
        text,
        author=author,
        decisions=json.loads(decisions.read_text()),
        admission=admission,
    )
    result = implementation_authorship.payload(rendered)
    assert result is not None
    return result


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
            f"{step}: no table starting {header.strip()} in the register; {next_step()}"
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
                    f"; {next_step()}"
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
            f"; {next_step()}"
        )
    row = _last_row(ledger, LEDGER_HEADER, step="read-progress")
    progress = row[header.index("Progress")]
    if PROGRESS_STATUS_LINE.fullmatch(progress) is None:
        raise RoundCloseError(
            "read-progress: the last Progress cell is not the rendered `**ELI5:**` "
            "status line"
            f"; {next_step()}"
        )
    return progress


def _row(cells: Sequence[str], *, step: str) -> str:
    for cell in cells:
        if "|" in cell:
            raise RoundCloseError(
                f"{step}: a raw bar is not writable in a table cell"
                f"; {next_step(f'{step} with no raw | inside any cell value')}"
            )
    return "| " + " | ".join(cells) + " |"


def append_row(
    register: Path,
    header: str,
    cells: Sequence[str],
    *,
    identity: int | None,
    step: str,
) -> dict[str, Any]:
    """Append one row to a register's own table, or report it already present.

    The register's own header decides the row width, so a table that grew a column
    refuses a short row here instead of writing a broken one. ``identity=None``
    appends unconditionally: the caller has already shown the row is new.
    """

    text = register.read_text(encoding="utf-8")
    lines = text.splitlines()
    start, end = _table_bounds(lines, header, step=step)
    width = len(lines[start].strip().strip("|").split("|"))
    if width != len(cells):
        raise RoundCloseError(
            f"{step}: the register's table has {width} columns, the row has "
            f"{len(cells)}"
            f"; {next_step()}"
        )
    wanted = cells[identity or 0].strip()
    if identity is not None:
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


def artifact_file(root: Path, value: str) -> Path:
    """Resolve an identity to its physical file; never use aliases as Git paths."""
    identity = canonical_ref(value).partition("#")[0]
    try:
        physical = lifecycle_paths.physical_path(root, identity)
    except lifecycle_paths.LifecyclePathError as refusal:
        raise RoundCloseError(
            f"artifact path {value!r} resolves to {len(refusal.present)} files"
            f"; {next_step()}"
        ) from None
    result = (root / physical).resolve()
    if not result.is_relative_to(root.resolve()):
        raise RoundCloseError(
            f"artifact path {value!r} escapes the repository; {next_step()}"
        )
    return result


def open_refs(root: Path) -> tuple[str, ...]:
    """Read the guard's counted set, including an explicitly confirmed closure.

    Both observation and replay consume this reader. Missing source findings or
    malformed output cannot masquerade as the successful closure of a known set.
    """

    cached = _SCOPED_GUARD_OUTPUTS.get((root.resolve(), "open"))
    stdout = (
        cached
        if cached is not None
        else run_step(
            "observe/open",
            [
                _python(),
                str(TOOLKIT_ROOT / "references" / "finding_guard.py"),
                "open",
                "--root",
                str(root),
            ],
        )
    )
    lines = stdout.splitlines()
    summary = re.fullmatch(r"open findings: (\d+) / (\d+)", lines[0] if lines else "")
    if summary is None or lines[1:3] != [
        "| State | Emitted | Severity | Finding | Evidence |",
        "|---|---|---|---|---|",
    ]:
        raise RoundCloseError(
            f"observe/open: missing or malformed counted finding table; {next_step()}"
        )
    count, total = int(summary[1]), int(summary[2])
    if total == 0 or count > total:
        raise RoundCloseError(
            "observe/open: no authoritative source findings or inconsistent open count"
            f"; {next_step()}"
        )
    refs: list[str] = []
    footers: set[str] = set()
    for line in lines[3:]:
        footer = re.fullmatch(
            r"(oldest open:|already closed: oldest closed) \d{4}-\d{2}-\d{2}; "
            r"newest: \d{4}-\d{2}-\d{2}; (emitted|closed) on ([1-9]\d*) distinct days",
            line,
        )
        if footer is not None:
            opened_footer = footer[1] == "oldest open:"
            available = count if opened_footer else total - count
            if (
                footer[1] in footers
                or int(footer[3]) > available
                or footer[2] != ("emitted" if opened_footer else "closed")
            ):
                raise RoundCloseError(
                    f"observe/open: inconsistent finding summary footer; {next_step()}"
                )
            footers.add(footer[1])
            continue
        match = OPEN_ROW.fullmatch(line)
        if footers or match is None or REF_TOKEN.fullmatch(match[1]) is None:
            raise RoundCloseError(
                "observe/open: malformed finding row or unexpected output"
                f"; {next_step()}"
            )
        refs.append(match[1])
    if len(refs) != count or len(set(refs)) != count:
        raise RoundCloseError(
            f"observe/open: finding rows disagree with counted summary; {next_step()}"
        )
    return tuple(dict.fromkeys(canonical_ref(ref) for ref in refs))


def open_set_digest(refs: Iterable[str]) -> str:
    """The ledger's own `O(n)` digest: sha256 over the sorted refs, one per line.

    Identical by construction to `_open_set_digest` in
    `references/review-cycle-phase-contract.py`; the ledger and the machine compare
    the same value, so the two must agree on the payload byte for byte.
    """

    return hashlib.sha256(
        "\n".join(sorted({canonical_ref(ref) for ref in refs})).encode("utf-8")
    ).hexdigest()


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
    outcomes: Sequence[str] = (),
    outcome_accounting: Mapping[str, Any] | None = None,
    global_gate_resumption: str | None = None,
    demote: Sequence[str] = (),
    demote_reason: str = "",
) -> dict[str, Any]:
    """Write one `O(n)` observation: digest, cardinality, left and entered.

    ``demote`` names IVs an earlier committed row promoted from below the floor
    (G-250) that no verifier carried: the row and one correction block that
    removes them from the target lineage from their first naming row on are
    validated together, because neither replays without the other (v117 CR-02).

    A missing `--previous` is a refusal at every iteration but the cycle's first
    (`OP-02`): `— (first observation)` is the iteration-0 row's own cell, so
    writing it for an unmeasured movement makes the two indistinguishable — in the
    exact cells the loop's stall terminator reads. Each observation retains its own
    refs snapshot beside the round's evidence, so the next one has a predecessor to
    be given. The snapshot is named for this ledger, because the round directory
    is shared by every cycle a repository runs: an earlier cycle's `open-refs-0.json`
    once stood in for a new cycle's O(0), and the next deltas were read against
    another cycle's set. A predecessor is admitted only when it holds exactly the
    set this ledger recorded for the previous observation.
    """

    if previous is None and iteration != 0:
        raise RoundCloseError(
            f"observe/previous: iteration {iteration} has no predecessor snapshot; "
            f"round {delivery_round - 1}'s close retained one under "
            f"`{(EVIDENCE_ROOT / f'round-{delivery_round - 1}').as_posix()}/` and "
            "`--previous` must name it. Only iteration 0 may carry "
            "`— (first observation)`, and a movement nobody measured is never it"
            f"; {next_step(NEXT_OBSERVE)}"
        )
    if iteration:
        _require_committed_lifecycle_corpus(
            root.resolve(), boundary="observe: an observation"
        )
    refs = open_refs(root.resolve())
    current = frozenset(canonical_ref(ref) for ref in refs)
    exact_targets = frozenset(
        canonical_ref(ref)
        for ref in _phase_contract()._normalise_ref_set(
            frozenset(target_subset), boundary="observe", label="target subset"
        )
    )
    if len(exact_targets) != len(target_subset):
        raise RoundCloseError(
            "observe/lineage: target subset must be duplicate-free"
            f"; {next_step(NEXT_OBSERVE)}"
        )
    digest = open_set_digest(current)
    if previous is None:
        prior: frozenset[str] | None = None
        left_cell = entered_cell = "— (first observation)"
        left: list[str] = []
        entered: list[str] = []
    else:
        loaded = json.loads(previous.read_text(encoding="utf-8"))
        prior = frozenset(canonical_ref(str(ref)) for ref in loaded["refs"])
        held = f"`{open_set_digest(prior)}` · {len(prior)}"
        recorded = _recorded_observation(ledger, iteration - 1)
        if recorded != held:
            raise RoundCloseError(
                f"observe/previous: `{previous}` holds {held}, but this ledger's "
                f"O({iteration - 1}) is {recorded or 'not recorded'}; pass the "
                "snapshot that observation retained"
                f"; {next_step(NEXT_OBSERVE)}"
            )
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
        _ref_cell(sorted(exact_targets)),
        f"`{guide}`",
        round_cost,
        progress,
        gate,
        terminator,
    )
    retained = (
        root.resolve()
        / EVIDENCE_ROOT
        / f"round-{delivery_round}"
        / f"{ledger.stem}-open-refs-{iteration}.json"
    )
    if retained.exists():
        kept = json.loads(retained.read_text(encoding="utf-8"))
        if kept.get("digest") != digest:
            raise RoundCloseError(
                f"observe/snapshot: `{retained}` already retains another open set "
                f"(`{kept.get('digest')}`); an observation never rewrites one"
                f"; {next_step(NEXT_OBSERVE)}"
            )
    correction = None
    if demote:
        from tools import observation_correction

        if exact_targets & {canonical_ref(ref) for ref in demote}:
            raise RoundCloseError(
                "observe: a demoted IV cannot stay in --target-subset"
                f"; {next_step(NEXT_OBSERVE)}"
            )

        named = {
            int(row[0])
            for _, row in observation_correction._rows(ledger.read_text()).values()
            if {canonical_ref(ref) for ref in demote}
            & {canonical_ref(ref) for ref in _ledger_refs(row[6])}
        }
        correction = observation_correction.derive(
            root=root.resolve(),
            ledger=ledger,
            iteration=min(named - {0}, default=0),
            redundant_iteration=None,
            reason=demote_reason,
            demote=demote,
        )
    _validate_observation_targets(
        root=root.resolve(),
        ledger=ledger,
        cells=cells,
        current=current,
        outcomes=outcomes,
        outcome_accounting=outcome_accounting,
        global_gate_resumption=global_gate_resumption,
        correction=correction,
    )
    written = append_row(
        ledger, LEDGER_HEADER, cells, identity=0, step="observe/ledger"
    )
    if correction is not None:
        observation_correction.append(ledger, correction)
    snapshot = {
        "schema": "round-close-open-refs-v1",
        "iteration": iteration,
        "delivery_round": delivery_round,
        "digest": digest,
        "cardinality": len(current),
        "refs": sorted(current),
    }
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


def _observation_verification_head(
    root: Path,
    guide: str,
    text: str,
    *,
    where: str = "observe/lineage",
    draft: tuple[str, str] | None = None,
) -> str | None:
    """Derive one committed guide-chain tip; ambiguity never selects a path.

    `observe`, `resume` and a verification draft's preflight read this one tip,
    so a parallel verification of one attempt is refused where it is published
    (pragmatic v162 CR-01). ``draft`` is that report's path and text.
    """
    own: dict[str, tuple[str, str | None]] = {}
    reports: dict[str, str] = {}
    texts = dict(_head_texts(root, LIFECYCLE_MARKDOWN))
    if draft is not None:
        texts[draft[0]] = draft[1]
    for path, report in texts.items():
        if not CARD_VERIFICATION.search(_unfenced(report)):
            continue
        sources = _report_guide_links(report)
        if not sources or canonical_ref(sources[0]) != canonical_ref(guide):
            continue
        own[canonical_ref(path)] = (path, _previous_head(report))
        reports[path] = report
    for retried in _retried_blocks(reports):
        del own[retried]
    tips = set(own) - {previous for _, previous in own.values() if previous}
    if len(tips) > 1 or (own and not tips):
        raise RoundCloseError(
            f"{where}: {guide} has no unique committed verification-chain head"
            + (
                ": "
                + ", ".join(sorted(f"`{own[tip][0]}`" for tip in tips))
                + "; a later verification of one attempt names the earlier one as its "
                "Previous verification-chain head"
                if len(tips) > 1
                else ""
            )
            + f"; {next_step()}"
        )
    if tips:
        return own[tips.pop()][0]
    roots = source_field(text)
    if len(roots) == 1 and "#" not in roots[0]:
        source, source_text = _committed_text(root, roots[0])
        if _unquoted(_package_field(source_text, "Mode")) == "closing":
            return _unquoted(_package_field(source_text, "Closing report"))
        if CARD_VERIFICATION.search("\n".join(report_preflight._visible(source_text))):
            return source
    return None


def target_subset_route(
    *,
    iteration: int,
    typed: frozenset[str],
    open_set: frozenset[str],
    prior_targets: frozenset[str] = frozenset(),
    held_target_ivs: frozenset[str] = frozenset(),
    decision_closed: frozenset[str] = frozenset(),
    below_floor: frozenset[str] = frozenset(),
    committed: bool = False,
    global_gate_resumption: str | None = None,
) -> str | None:
    """The lawful route of a refused observation target subset, from the replay's sets.

    A typed row's route is `observe` with one `--target-subset` per lawful ref:
    the row's own refs, the open prior targets and the held target IVs, less refs
    outside the open set, decision-closed refs and held below-floor refs. A
    committed row's route is `correct-observation --restore` per held target IV
    it omitted, plain `correct-observation` for a completely omitted subset whose
    prior targets hold every omitted IV, or none: observe's pre-write replay
    mirrors every other refusal of a committed row (pragmatic v165 CR-02). A
    replay under a Global-gate resumption act names that act on either route.
    """

    act = (
        ""
        if global_gate_resumption is None
        else f" --global-gate-resumption {global_gate_resumption}"
    )
    if committed:
        correction = NEXT_CORRECT_OBSERVATION.replace("<n>", str(iteration)) + act
        allowed = open_set - decision_closed - below_floor
        restore = sorted((held_target_ivs & allowed) - typed)
        if (prior_targets & allowed) - typed - held_target_ivs:
            return None if typed or set(restore) - prior_targets else correction
        if not restore:
            return None
        return correction + "".join(f" --restore {ref}" for ref in restore)
    lawful = (
        ((typed | prior_targets | held_target_ivs) & open_set)
        - decision_closed
        - below_floor
    )
    return (
        NEXT_OBSERVE.replace("<n>", str(iteration))
        + act
        + "".join(f" --target-subset {ref}" for ref in sorted(lawful))
    )


def _validate_observation_targets(
    *,
    root: Path,
    ledger: Path,
    cells: tuple[str, ...],
    current: frozenset[str],
    outcomes: Sequence[str] = (),
    outcome_accounting: Mapping[str, Any] | None = None,
    global_gate_resumption: str | None = None,
    correction: Mapping[str, Any] | None = None,
) -> None:
    """Validate a prospective row through the same oracle before writing either file.

    The first guide owns O(0)'s initial targets. Once verification exists, replay
    the committed chain with this row held only in memory: this retains earlier
    guide targets, dirty IV holds, typed decision closures, cost and terminators.
    """
    contract = _phase_contract()
    iteration = int(cells[0])
    guide = canonical_ref(cells[7].strip("`"))
    file = artifact_file(root, guide)
    text = file.read_text(encoding="utf-8")
    artifact, _ = report_preflight._guard()._artifact_from_text(guide, text)
    if artifact.errors or not artifact.cards:
        raise RoundCloseError(
            f"observe/lineage: {guide} must supply a readable guide with source refs"
            + (": " + "; ".join(artifact.errors) if artifact.errors else "")
            + f"; {next_step()}"
        )
    _, _, rows = _register_rows(
        ledger.read_text(encoding="utf-8").splitlines(),
        LEDGER_HEADER,
        step="observe/lineage",
    )
    existing = [row for _, row in rows if row[0] == cells[0]]
    if existing and existing != [list(cells)]:
        raise RoundCloseError(
            f"observe/ledger: O({iteration}) already exists with different metadata"
            f"; {next_step()}"
        )
    head = _observation_verification_head(root, guide, text)
    if iteration and head is not None:
        resume_machine(
            root=root,
            guide=guide,
            verification=head,
            ledger=ledger,
            outcomes=outcomes,
            outcome_accounting=outcome_accounting,
            global_gate_resumption=global_gate_resumption,
            _prospective_observation=cells,
            _prospective_open_set=current,
            _prospective_correction=correction,
        )
        return
    # Before a completed verification there are no machine-held IVs. Retain the
    # initial guide's sources and every target of the preceding observation.
    targets = frozenset(
        canonical_ref(ref) for card in artifact.cards for ref in card.sources
    )
    if iteration == 0:
        # Resume seeds bootstrap pointers with every initial guide source. Apply
        # the oracle's same subset invariant before admitting those pointers.
        contract.validate_observation_targets(
            open_set=current, target_subset=targets, prior_targets=targets
        )
    if iteration:
        previous = [row for _, row in rows if row[0] == str(iteration - 1)]
        if len(previous) != 1 or canonical_ref(previous[0][7].strip("`")) != guide:
            raise RoundCloseError(
                "observe/lineage: an unverified guide cannot replace the preceding guide"
                f"; {next_step(NEXT_IMPL_VERIFY)}"
            )
        targets |= frozenset(canonical_ref(ref) for ref in _ledger_refs(previous[0][6]))
    typed = frozenset(canonical_ref(ref) for ref in _ledger_refs(cells[6]))
    try:
        snapshot = contract.IterationSnapshot.derive(
            iteration=0,
            previous_open=None,
            current_open=current,
            target_subset=typed,
        )
        contract.validate_observation_targets(
            open_set=snapshot.open_set,
            target_subset=snapshot.target_subset,
            prior_targets=targets,
        )
    except contract.ScopeViolation as error:
        route = target_subset_route(
            iteration=iteration, typed=typed, open_set=current, prior_targets=targets
        )
        raise RoundCloseError(
            f"{error}; the replay admits this --target-subset list; {next_step(route)}"
        ) from None


def _recorded_observation(ledger: Path, iteration: int) -> str | None:
    """The `O(n) digest + cardinality` cell this ledger recorded for `iteration`."""

    name = "O(n) digest + cardinality"
    lines = ledger.read_text(encoding="utf-8").splitlines()
    columns = _table_columns(ledger, LEDGER_HEADER, step="observe/previous")
    if columns.count(name) != 1:
        raise RoundCloseError(
            f"observe/previous: {ledger} has no single `{name}` column, so no "
            "predecessor can be checked against it"
            f"; {next_step()}"
        )
    column = columns.index(name)
    _, _, rows = _register_rows(lines, LEDGER_HEADER, step="observe/previous")
    cells = []
    for position, row in rows:
        if row[0] != str(iteration):
            continue
        if len(row) != len(columns):
            raise RoundCloseError(
                f"observe/previous: {ledger} line {position + 1} has {len(row)} "
                f"cells for {len(columns)} columns"
                f"; {next_step()}"
            )
        cells.append(row[column])
    return cells[-1] if cells else None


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
            f"; {next_step(NEXT_STAGE_ROW)}"
        )


def _stage_rank(value: str) -> int | None:
    """A status cell's place in its one-way order: owed, then in flight, then done."""

    if value == "**owed**":
        return 0
    if value == "**in flight**":
        return 1
    return 2 if value.startswith("done") else None


def stage_row(
    *,
    stages: Path,
    guide: str,
    implementation: str,
    verification: str,
    outcome: str,
) -> dict[str, Any]:
    """Validate the row's own status cells, then move the guide's stages forward.

    The table is append-only (`OP-33`): a row identical to the guide's latest is
    reported done, a forward move appends a row readers take as that guide's
    latest, and a move back is refused naming the guide. Once the latest row's
    verification is done, a `done` implementation report no earlier row of the
    guide named opens its next delivery round, whose verification starts again;
    a report an earlier round recorded is refused.
    """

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
            f"; {next_step()}"
        ) from error
    lines = stages.read_text(encoding="utf-8").splitlines()
    _, _, rows = _register_rows(lines, STAGE_HEADER, step="stage-row")
    history = [row for _, row in rows if len(row) == len(cells) and row[0] == cells[0]]
    latest = history[-1] if history else None
    moved = latest is not None and latest != list(cells)
    if latest is not None and moved:
        prior = dict(zip(columns, latest, strict=True))
        reports = ("impl", "impl-verify")
        named = {
            cell
            for row in history
            for column, cell in zip(columns, row, strict=True)
            if column in reports and cell.startswith("done")
        }
        opens = (
            "impl" in prior
            and _stage_rank(prior.get("impl-verify", "")) == 2
            and implementation.startswith("done")
            and implementation not in named
        )
        recorded = named if opens else named - {prior.get(column) for column in reports}
        for column, old, new in zip(columns, latest, cells, strict=True):
            if column in reports and new in recorded:
                raise RoundCloseError(
                    f"stage-row/{column}: `{guide}` recorded {new} in an earlier "
                    "delivery round; a later round names its own reports"
                    f"; {next_step(NEXT_STAGE_ROW)}"
                )
            if opens and column in reports:
                continue
            before, after = _stage_rank(old), _stage_rank(new)
            if old != new and (before is None or after is None or after <= before):
                raise RoundCloseError(
                    f"stage-row/{column}: `{guide}` is already {old}; a stage moves "
                    f"only forward (owed, in flight, done), never to {new}"
                    f"; {next_step(NEXT_STAGE_ROW)}"
                )
    written = append_row(
        stages,
        STAGE_HEADER,
        cells,
        identity=None if moved else 0,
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
        raise RoundCloseError(
            f"retain --round must be positive; {next_step(NEXT_RETAIN)}"
        )
    records = records.resolve()
    destination = (root.resolve() / EVIDENCE_ROOT / f"round-{delivery_round}").resolve()
    if files:
        candidates: list[Path] = []
        for name in files:
            candidate = (records / name).resolve()
            if not candidate.is_relative_to(records):
                raise RoundCloseError(
                    f"retain: {name} resolves outside the records directory"
                    f"; {next_step(NEXT_RETAIN)}"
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


@lru_cache(maxsize=1)
def _phase_contract() -> Any:
    path = TOOLKIT_ROOT / "references" / "review-cycle-phase-contract.py"
    spec = importlib.util.spec_from_file_location("review_cycle_phase_contract", path)
    if spec is None or spec.loader is None:  # pragma: no cover - import machinery
        raise RoundCloseError(f"replay: cannot load {path}; {next_step()}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _last_row(register: Path, header: str, *, step: str) -> list[str]:
    lines = register.read_text(encoding="utf-8").splitlines()
    start, end = _table_bounds(lines, header, step=step)
    _, _, rows = _register_rows(lines, header, step=step)
    if not rows:
        raise RoundCloseError(
            f"{step}: the register's table carries no row; {next_step()}"
        )
    row = [cell.strip() for cell in lines[end - 1].strip().strip("|").split("|")]
    width = len(lines[start].strip().strip("|").split("|"))
    if len(row) != width:
        kind = "iteration-ledger" if header == LEDGER_HEADER else "register"
        raise RoundCloseError(
            f"{step}: the last {kind} row does not match its header; {next_step()}"
        )
    return row


def _ledger_spent_rounds(ledger: Path, row: Sequence[str]) -> int:
    columns = _table_columns(ledger, LEDGER_HEADER, step="replay/ledger")
    if columns.count("Delivery round") != 1:
        raise RoundCloseError(
            "replay/ledger: the iteration ledger must have one Delivery round column"
            f"; {next_step()}"
        )
    value = row[columns.index("Delivery round")]
    matched = re.fullmatch(r"(\d+)(?: \(bootstrap\))?", value)
    if matched is None:
        raise RoundCloseError(
            "replay/ledger: latest Delivery round is not a non-negative count"
            f"; {next_step()}"
        )
    return int(matched.group(1))


def _committed_blob(root: Path, head: str, path: PhysicalPath, *, label: str) -> bytes:
    candidate = Path(path)
    if candidate.is_absolute() or ".." in candidate.parts or candidate.suffix != ".md":
        raise RoundCloseError(
            f"{label}: {path!r} is not a safe Markdown path; {next_step()}"
        )

    def read() -> bytes:
        try:
            return lifecycle_paths.blob_at(root, head, path)
        except lifecycle_paths.GitReadFailed as error:
            raise RoundCloseError(
                f"{label}: {path} is unavailable at {head}; {next_step(NEXT_COMMIT)}"
            ) from error

    return (
        scoped_read(("bytes", "git", "-C", str(root), "show", head, path), read)
        if _full_shas(head)
        else read()
    )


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
        raise RoundCloseError(
            f"replay/ledger: ledger lies outside its Git worktree; {next_step()}"
        )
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
            f"; {next_step(NEXT_COMMIT)}"
        )
    head = git(root, "replay/ledger-head", "rev-parse", "HEAD")
    _require_sha(head, label="replay ledger HEAD")
    committed = _committed_blob(
        root,
        head,
        lifecycle_paths.physical_path(root, relative),
        label="replay/committed-ledger",
    )
    current = ledger.read_bytes()
    if committed != current:
        raise RoundCloseError(
            "replay/ledger: working ledger bytes differ from the committed HEAD blob"
            f"; {next_step(NEXT_COMMIT)}"
        )
    plan = _package_field(current.decode("utf-8"), "Cycle plan")
    if plan is None or plan.strip("`") != package.get("parent_cycle"):
        raise RoundCloseError(
            "replay/ledger: committed cycle plan differs from the current package parent cycle"
            f"; {next_step()}"
        )
    for field in ("goal_doc", "first_guide", "parent_cycle"):
        _committed_blob(
            root,
            head,
            lifecycle_paths.committed_physical_path(root, head, str(package[field])),
            label=f"replay/current-package-{field}",
        )
    goal = _committed_blob(
        root,
        head,
        lifecycle_paths.committed_physical_path(root, head, str(package["goal_doc"])),
        label="replay/current-package-goal",
    )
    if hashlib.sha256(goal).hexdigest() != package.get("goal_sha256"):
        raise RoundCloseError(
            "replay/current-package: Goal digest differs from the committed blob"
            f"; {next_step()}"
        )
    _committed_blob(
        root,
        head,
        lifecycle_paths.committed_physical_path(root, head, current_guide),
        label="replay/current-package-guide",
    )
    return {
        "ledger_path": relative,
        "ledger_commit": head,
        "ledger_sha256": hashlib.sha256(committed).hexdigest(),
        "spent_rounds": spent_rounds,
    }


def _visible_fields(text: str, label: str) -> list[str]:
    """Every reader-visible value of one bold field, in order.

    `report_preflight._visible` is the lifecycle's one reader-visible line model
    (`finding_guard._reader_visible`): an HTML comment, a fence or a quoted
    example is not a field, so it can neither stand in for nor hide a real one.
    """
    visible = "\n".join(report_preflight._visible(text))
    return [
        _continued_value(visible, match)
        if label in SOURCE_FIELD_LABELS
        else match.group("value").strip()
        for match in FIELD_VALUE.finditer(visible)
        if match.group("label").strip() == label
    ]


def _package_field(text: str, label: str) -> str | None:
    """One reader-visible metadata field; examples cannot approve a package."""
    values = _visible_fields(text, label)
    if len(values) > 1:
        raise RoundCloseError(f"package: duplicate {label} metadata; {next_step()}")
    return values[0] if values else None


def _package_text(root: Path, path: str) -> str:
    if Path(path).suffix != ".md":
        raise RoundCloseError(f"package: unsafe Markdown path {path!r}; {next_step()}")
    return artifact_file(root, path).read_text(encoding="utf-8")


def _package_facts(facts_file: Path) -> dict[str, Any]:
    """Package facts with every finding and card ref folded to its identity.

    `finding_guard open` prints the identity, a new-layout file sits under
    `docs/plumbrule/`, and a facts file may carry either form. Path fields stay
    as written; a ref's file is opened through `artifact_file`.
    """
    facts = dict(json.loads(facts_file.read_text(encoding="utf-8")))
    pointers = facts["pointers"] = dict(facts["pointers"])
    for owner, key in (
        (pointers, "target_open_refs"),
        (pointers, "global_open_set"),
        (facts, "target_cards"),
        (facts, "target_findings"),
        (facts, "attempted_cards"),
    ):
        owner[key] = sorted({canonical_ref(ref) for ref in owner[key]})
    return facts


def _package_tuple(path: str, text: str) -> dict[str, str]:
    """Reuse the CommonMark package reader; no second tuple grammar."""
    try:
        found = context_packet._package_tuple(
            context_packet._document(path, text.encode("utf-8"))
        )
    except context_packet.PacketRefused as error:
        detail, route = untail(error)
        raise RoundCloseError(f"package: {detail}; {next_step(route)}") from error
    if found is None:
        raise RoundCloseError(f"package: missing Goal tuple in {path}; {next_step()}")
    fields = {key: value.strip("`") for key, value in found[0].items()}
    if "Severity filter" in fields:
        fields["Severity floor"] = fields.pop("Severity filter")
    return fields


def _bc_rows(text: str) -> tuple[str, ...]:
    return tuple(
        line
        for line in report_preflight._visible(text)
        if re.match(r"^\|\s*BC-\d+\s*\|", line)
    )


def package_surfaces(root: Path, facts: Mapping[str, Any]) -> None:
    """Bind existing phase-contract facts to editable Markdown before freezing.

    Identity, source/card syntax, correction adjudication and ownership retain
    their existing readers. This joins their inputs; it creates no lifecycle state.
    """
    from tools import round_evidence, tier_honouring

    pointers, package = facts["pointers"], facts["terminal_context"]
    goal_path = package["goal_doc"]
    paths = {goal_path, package["first_guide"], pointers["current_guide"]}
    if package["parent_cycle"] != "none — standalone goal":
        paths.add(package["parent_cycle"])
    texts = {path: _package_text(root, path) for path in paths}
    expected = {
        "Goal doc": goal_path,
        "First guide": package["first_guide"],
        "Parent cycle": package["parent_cycle"],
        "Severity floor": pointers["severity_floor"],
        "Start profile": package["start_profile"],
    }
    for path, text in texts.items():
        budget = _package_field(text, "Budget state")
        if budget is not None and budget != "approved":
            raise RoundCloseError(
                f"package: budget is not approved in {path}: {budget}"
                f"; {next_step(NEXT_PACKAGE)}"
            )
        if _package_tuple(path, text) != expected:
            raise RoundCloseError(
                f"package: Goal tuple differs in {path}; {next_step(NEXT_PACKAGE)}"
            )
    goal = texts[goal_path]
    if hashlib.sha256(goal.encode("utf-8")).hexdigest() != package["goal_sha256"]:
        raise RoundCloseError(
            "package: Goal digest differs from its current bytes"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    bc_ids = tuple(row.split("|", 2)[1].strip() for row in _bc_rows(goal))
    if bc_ids != tuple(package["business_criterion_ids"]):
        raise RoundCloseError(
            f"package: BC inventory differs from Goal rows; {next_step(NEXT_PACKAGE)}"
        )
    roots = goal_source_roots(_package_field(goal, "Source reports"))
    if roots != tuple(pointers["root_sources"]):
        # Name both lists and the side resume reads (pragmatic v162 CR-01).
        raise RoundCloseError(
            "package: ordered source roots differ from Goal: facts root_sources "
            f"{list(pointers['root_sources'])}, Goal Source reports {list(roots)}; "
            "resume reads root_sources and outcome_pending from the Goal, so write its "
            "list into the facts' root_sources: a root removed from the Goal is never "
            "measured by a closing outcome"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    bound_surfaces = {goal_path, package["parent_cycle"]} & paths
    for path in bound_surfaces:
        text = texts[path]
        bound = _package_field(text, "Round bound")
        if bound is None:
            legacy = re.search(
                r"(?m)^(?:\| round bound \| |- Max delivery rounds: )(\d+)\b",
                "\n".join(report_preflight._visible(text)),
            )
            bound = legacy.group(1) if legacy else None
        if bound != str(pointers["round_bound"]):
            raise RoundCloseError(
                f"package: {path} must record the selected positive Round bound; "
                "unlimited is unsupported and must not be replaced by a default"
                f"; {next_step(NEXT_PACKAGE)}"
            )
    guard = report_preflight._guard()
    guide_path = pointers["current_guide"]
    guide = guard.parse_artifact(root, root / guide_path)
    if guide.errors:
        raise RoundCloseError(
            "package: " + "; ".join(guide.errors) + f"; {next_step(NEXT_PACKAGE)}"
        )
    canonical = canonical_ref
    guide_cards = {canonical(card.key) for card in guide.cards}
    target_cards = {canonical(ref) for ref in facts["target_cards"]}
    if guide_cards != target_cards:
        raise RoundCloseError(
            "package: target cards differ from current guide: only in facts "
            f"{sorted(target_cards - guide_cards)}, only in guide "
            f"{sorted(guide_cards - target_cards)}"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    card_sources = {
        canonical(source) for card in guide.cards for source in card.sources
    }
    target_findings = {canonical(ref) for ref in facts["target_findings"]}
    if card_sources != target_findings:
        raise RoundCloseError(
            "package: target findings differ from final card Source refs: only in "
            f"facts {sorted(target_findings - card_sources)}, only in cards "
            f"{sorted(card_sources - target_findings)}"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    available: set[LifecycleRef] = set()
    source_paths = {canonical(path) for path in roots} | {
        canonical(ref.rpartition("#")[0]) for ref in target_findings
    }
    for path in source_paths:
        _package_text(root, path)
        source = guard.parse_artifact(root, artifact_file(root, path))
        available.update(
            canonical(f"{source.ref_path}#{identifier}")
            for identifier in source.findings
        )
    if card_sources - available:
        raise RoundCloseError(
            "package: card sources are missing from exact source reports"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    if not set(pointers["target_open_refs"]).issubset(facts["target_findings"]):
        raise RoundCloseError(
            "package: open target subset contains unplanned findings"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    guide_text = texts[guide_path]
    correction_errors = round_evidence.measurement_correction_errors(
        root, guide_path, guide_text
    )
    if correction_errors:
        detail, route = untail(correction_errors, NEXT_PACKAGE)
        raise RoundCloseError(f"package: {detail}; {next_step(route)}")
    for wave in sorted({agent.wave for agent in tier_honouring.read_plan(guide_text)}):
        if round_evidence.plan_admission(guide_text, wave)["refusals"]:
            raise RoundCloseError(
                f"package: final execution-plan ownership refuses wave {wave}"
                f"; {next_step(NEXT_PLAN_ADMISSION.replace('<wave>', str(wave)))}"
            )


def _blob_spent_rounds(blob: bytes, *, step: str) -> int:
    """A committed ledger blob's spent rounds, read by the existing register reader.

    The reader owns row shape and the Delivery round column; it reads a file, so
    the blob is materialized once in a scratch directory and never in the tree.
    """
    with tempfile.TemporaryDirectory() as scratch:
        old_ledger = Path(scratch) / "ledger.md"
        old_ledger.write_bytes(blob)
        return _ledger_spent_rounds(
            old_ledger, _last_row(old_ledger, LEDGER_HEADER, step=step)
        )


def cost_predecessor(
    root: Path, ledger_text: str
) -> tuple[str, str, str, bytes, int] | None:
    """A ledger's proven `Cost predecessor`: path, commit, digest, blob, spent rounds.

    None when the ledger names none. Otherwise the header must name an exact path
    and full commit reachable from HEAD, and the committed blob must match the
    recorded SHA-256 before its spent rounds are read: this is the only cost a
    successor ledger may carry that its own guide did not spend.
    """
    predecessor = _package_field(ledger_text, "Cost predecessor")
    if predecessor is None:
        return None
    match = re.fullmatch(r"`([^`]+)` at `([0-9a-f]{40})`", predecessor)
    if match is None:
        raise RoundCloseError(
            "package: Cost predecessor must name an exact ledger path and full commit"
            f"; {next_step()}"
        )
    path, commit = match.groups()
    head = git(root, "package/head", "rev-parse", "HEAD")
    if not _is_ancestor(root, commit, head):
        raise RoundCloseError(
            f"package: predecessor commit is not reachable from HEAD; {next_step()}"
        )
    blob = _committed_blob(
        root,
        commit,
        lifecycle_paths.committed_physical_path(root, commit, path),
        label="package/cost-predecessor",
    )
    digest = hashlib.sha256(blob).hexdigest()
    if (_package_field(ledger_text, "Predecessor SHA-256") or "").strip("`") != digest:
        raise RoundCloseError(
            f"package: predecessor ledger digest differs; {next_step()}"
        )
    return (
        path,
        commit,
        digest,
        blob,
        _blob_spent_rounds(blob, step="package/predecessor"),
    )


def correction_predecessor(
    root: Path, ledger: Path, facts: Mapping[str, Any], spent_rounds: int
) -> dict[str, Any] | None:
    """A metadata successor keeps committed predecessor cost, BCs and roots.

    The committed ledger remains the sole counter. Historical tuple spelling is
    retained as provenance, never passed off as a valid new terminal context.
    """
    text = ledger.read_text(encoding="utf-8")
    proven = cost_predecessor(root, text)
    if proven is None:
        goal = _package_text(root, facts["terminal_context"]["goal_doc"])
        if spent_rounds and _package_field(goal, "Migration predecessor") is not None:
            raise RoundCloseError(
                "package: attempted metadata correction needs a Cost predecessor"
                f"; {next_step(NEXT_COST_PREDECESSOR)}"
            )
        return None
    path, commit, digest, blob, old_rounds = proven
    _, _, successor_rows = _register_rows(
        text.splitlines(), LEDGER_HEADER, step="package/successor-baseline"
    )
    successor_counts = [_ledger_spent_rounds(ledger, row) for _, row in successor_rows]
    if (
        not successor_counts
        or successor_counts[0] != old_rounds
        or successor_counts[-1] != spent_rounds
        or any(
            current < previous
            for previous, current in zip(
                successor_counts, successor_counts[1:], strict=False
            )
        )
    ):
        raise RoundCloseError(
            "package: predecessor delivery rounds must be preserved exactly in the baseline; successor cost cannot decrease"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    old_plan = _package_field(blob.decode("utf-8"), "Cycle plan")
    if old_plan is None:
        raise RoundCloseError(
            "package: predecessor ledger names no Cycle plan"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    plan_path = old_plan.strip("`")
    old_tuple = _package_tuple(
        plan_path,
        _committed_blob(
            root,
            commit,
            lifecycle_paths.committed_physical_path(root, commit, plan_path),
            label="package/predecessor-plan",
        ).decode("utf-8"),
    )
    old_goal = _committed_blob(
        root,
        commit,
        lifecycle_paths.committed_physical_path(root, commit, old_tuple["Goal doc"]),
        label="package/predecessor-goal",
    ).decode("utf-8")
    _committed_blob(
        root,
        commit,
        lifecycle_paths.committed_physical_path(root, commit, old_tuple["First guide"]),
        label="package/predecessor-guide",
    )
    new_goal = _package_text(root, facts["terminal_context"]["goal_doc"])
    exact_predecessors = {
        old_tuple[key] for key in ("Goal doc", "First guide", "Parent cycle")
    }
    if (
        set(BACKTICKED.findall(_package_field(new_goal, "Migration predecessor") or ""))
        != exact_predecessors
    ):
        raise RoundCloseError(
            "package: correction must preserve all exact predecessor package refs"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    new_package = facts["terminal_context"]
    if exact_predecessors & {
        new_package[key] for key in ("goal_doc", "first_guide", "parent_cycle")
    }:
        raise RoundCloseError(
            "package: correction must use new package paths without rewriting predecessors"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    if _bc_rows(old_goal) != _bc_rows(new_goal):
        raise RoundCloseError(
            "package: metadata correction cannot change business criteria"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    if _package_field(old_goal, "Source reports") != _package_field(
        new_goal, "Source reports"
    ):
        raise RoundCloseError(
            "package: metadata correction cannot change source roots"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    current_tuple = _package_tuple(facts["terminal_context"]["goal_doc"], new_goal)
    if any(
        old_tuple[key] != current_tuple[key]
        for key in ("Severity floor", "Start profile")
    ):
        raise RoundCloseError(
            "package: metadata correction cannot change floor or profile"
            f"; {next_step(NEXT_PACKAGE)}"
        )
    for source in facts["pointers"]["root_sources"]:
        if _committed_blob(
            root,
            commit,
            lifecycle_paths.committed_physical_path(root, commit, source),
            label="package/predecessor-source",
        ) != lifecycle_paths.read_artifact_bytes(
            root, lifecycle_paths.physical_path(root, source)
        ):
            raise RoundCloseError(
                "package: metadata correction cannot rewrite source requirements"
                f"; {next_step(NEXT_PACKAGE)}"
            )
    return {
        "ledger_path": path,
        "ledger_commit": commit,
        "ledger_sha256": digest,
        "spent_rounds": old_rounds,
    }


def _package_bootstrap(contract: Any, facts: Mapping[str, Any]) -> tuple[Any, Any]:
    """The same executable identity and budget checks before drafts and at replay."""
    pointers, package = facts["pointers"], facts["terminal_context"]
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
        round_bound=pointers["round_bound"],
    )
    terminal_context = contract.TerminalPackageContext(
        goal_doc=package["goal_doc"],
        goal_sha256=package["goal_sha256"],
        first_guide=package["first_guide"],
        parent_cycle=package["parent_cycle"],
        entry_guide=package["entry_guide"],
        severity_floor=contract.SeverityFloor(package["severity_floor"]),
        start_profile=package["start_profile"],
        business_criterion_ids=tuple(package["business_criterion_ids"]),
    )
    return bootstrap, terminal_context


def replay(
    *, facts_file: Path, ledger: Path, stages: Path, draft_root: Path | None = None
) -> dict[str, Any]:
    """Rehydrate the phase machine over the registers and print the admission.

    The registers carry what the round already recorded — the guide the stage table
    says is in flight and the last observation the ledger wrote — and the facts file
    carries the package identity and open sets no Markdown cell holds. The current
    scope starts at `O(0)`; a nonzero committed ledger count enters as cost only,
    never as a historical verdict or predecessor head.
    """

    contract = _phase_contract()
    facts = _package_facts(facts_file)
    pointers = dict(facts["pointers"])
    package = dict(facts["terminal_context"])
    _last_row(stages, STAGE_HEADER, step="replay/stages")
    # A stage moving forward appends its guide's row again (`OP-33`), so the guide
    # in flight is the newest one the table introduces, not the last row's.
    _, _, stage_rows = _register_rows(
        stages.read_text(encoding="utf-8").splitlines(),
        STAGE_HEADER,
        step="replay/stages",
    )
    stage_guide = list(dict.fromkeys(row[0] for _, row in stage_rows))[-1].strip("`")
    if canonical_ref(stage_guide) != canonical_ref(pointers["current_guide"]):
        raise RoundCloseError(
            f"replay/stages: the stage table's newest guide is {stage_guide}, the "
            f"facts replay {pointers['current_guide']}"
            f"; {next_step(NEXT_STAGE_ROW)}"
        )
    previous = _last_row(ledger, LEDGER_HEADER, step="replay/ledger")
    bootstrap, terminal_context = _package_bootstrap(contract, facts)
    floor = bootstrap.severity_floor
    root = draft_root or Path(
        run_step(
            "package/root",
            ["git", "-C", str(ledger.parent), "rev-parse", "--show-toplevel"],
        ).strip()
    )
    if draft_root is None:
        guide_name = Path(pointers["current_guide"]).stem
        candidates = _tracked(
            root.resolve(),
            f"docs/impl-guides/{guide_name}-*report-*.md",
            f"docs/plumbrule/impl-guides/{guide_name}-*report-*.md",
        )
        if candidates:
            raise RoundCloseError(
                "replay is cost-only bootstrap; current delivery reports exist: use resume --root --guide --verification --ledger with the exact committed head (finish an interrupted verification first)"
                f"; {next_step(NEXT_RESUME)}"
            )
    package_surfaces(root.resolve(), facts)
    spent_rounds = _ledger_spent_rounds(ledger, previous)
    predecessor = correction_predecessor(root.resolve(), ledger, facts, spent_rounds)
    committed_cost: dict[str, Any] | None = None
    if spent_rounds:
        committed_cost = (
            predecessor
            if draft_root is not None
            and predecessor is not None
            and predecessor["spent_rounds"] == spent_rounds
            else committed_ledger_cost(
                ledger,
                spent_rounds=spent_rounds,
                package=package,
                current_guide=pointers["current_guide"],
            )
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
        # The facts fold card and finding refs and keep path fields as written;
        # the contract compares its scope, pointers and context exactly.
        roots = tuple(map(canonical_ref, pointers["root_sources"]))
        bootstrap = replace(
            bootstrap,
            current_guide=canonical_ref(bootstrap.current_guide),
            root_sources=roots,
            outcome_pending=roots,
            work_source=canonical_ref(bootstrap.work_source),
        )
        terminal_context = replace(
            terminal_context, entry_guide=canonical_ref(terminal_context.entry_guide)
        )
        resume_scope = contract.ContinuationResumeScope(
            package_identity=identity,
            resume_guide=bootstrap.current_guide,
            resume_roots=roots,
            active_round_bound=pointers["round_bound"],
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
        guide=bootstrap.current_guide,
        attempted_cards=frozenset(facts["attempted_cards"]),
    )
    if draft_root is not None and blocked is not None:
        own = _own_command(
            *("package-preflight", "--root", draft_root, "--facts", facts_file),
            *("--ledger", ledger, "--stages", stages),
        )
        route = _handover_route(contract, blocked, own, root=root)
        raise RoundCloseError(
            f"package: no executable next attempt: {blocked.render()}\n"
            f"{handover_step(blocked, route)}"
        )
    admission = machine.pointers.pending_implementation_attempt
    return {
        "schema": "package-preflight-v1"
        if draft_root is not None
        else "round-close-replay-v1",
        "metadata_correction_predecessor": predecessor,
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


#: The live execution ledger's directory; the terminal ledger stays in the guide's.
CYCLE_STATE_ROOT = Path("docs") / "cycle-state"
#: `review-cycle/SKILL.md`'s `## Iteration ledger` table header, byte for byte.
LEDGER_TABLE = (
    "| Iter | Delivery round | Phase | O(n) digest + cardinality | exact left(n) | "
    "exact entered(n) | exact target subset | Current guide | Round cost | "
    "Progress | Gate | Terminator |\n|" + "---|" * 12
)
STAGE_TABLE = "| " + " | ".join(STAGE_COLUMNS) + " |\n|" + "---|" * len(STAGE_COLUMNS)
STAGE_OWED = "**owed**"


def _minute_stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M")


def _existing_cycle_ledgers(root: Path, parent: str) -> list[str]:
    """Every tree's execution ledger for this Cycle plan, named with its trees."""
    from tools import inner_redispatch

    seen: dict[str, list[str]] = {}
    for tree in inner_redispatch.LEDGER_TREES:
        for path in inner_redispatch.cycle_ledgers(root, parent, tree=tree):
            seen.setdefault(path, []).append(tree)
    return [f"{path} ({', '.join(trees)})" for path, trees in sorted(seen.items())]


def _remove_created(files: Sequence[Path], directories: Sequence[Path]) -> None:
    """Undo only what this invocation created: its files, then its empty directories."""
    for path in files:
        path.unlink(missing_ok=True)
    for directory in directories:
        try:
            directory.rmdir()
        except OSError:
            continue


def ledger_init(
    *, root: Path, facts_file: Path, cost_predecessor: str | None
) -> dict[str, Any]:
    """Create a new cycle's live execution ledger and stage table, once.

    The ledger is the input every writer admission, replay, resume and the
    terminal owner read; nothing else creates it. Its O(0) row is written by
    `observe`, its first stage row by `stage_row`, and the full package check is
    `replay` over the draft. A refusal anywhere removes only the files created
    here. The outputs are staged, never committed, so the package commit stays
    atomic; a second record for the same Cycle plan, in any tree, is refused.
    """
    from tools import inner_redispatch

    root = root.resolve()
    facts = _package_facts(facts_file)
    _package_bootstrap(_phase_contract(), facts)
    pointers, package = facts["pointers"], facts["terminal_context"]
    parent = str(package["parent_cycle"])
    if parent.strip("`").casefold() in inner_redispatch.STANDALONE_PARENTS:
        raise RoundCloseError(
            f"ledger-init: Parent cycle `{parent}` is a standalone Goal; it keeps no "
            "cycle ledger and launches through the standalone mutable execution "
            "record (references/execution-cost-controls.md)"
            f"; {next_step(NEXT_START_IMPL)}"
        )
    guide = str(pointers["current_guide"])
    if canonical_ref(guide) != canonical_ref(str(package["first_guide"])):
        raise RoundCloseError(
            f"ledger-init: current guide {guide} is not the First guide "
            f"{package['first_guide']}; a replan continues the cycle's existing ledger"
            f"; {next_step(NEXT_RESUME)}"
        )
    goal = _package_text(root, str(package["goal_doc"]))
    if (
        _package_field(goal, "Migration predecessor") is not None
        and cost_predecessor is None
    ):
        raise RoundCloseError(
            "ledger-init: the Goal names a Migration predecessor; pass "
            "--cost-predecessor <ledger>@<full sha> so its spent rounds carry over"
            f"; {next_step(NEXT_COST_PREDECESSOR)}"
        )
    stem = Path(guide).stem
    reports = run_step(
        "ledger-init/reports",
        [
            "git",
            "-C",
            str(root),
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            f"docs/impl-guides/{stem}-*report-*.md",
            f"docs/plumbrule/impl-guides/{stem}-*report-*.md",
        ],
    )
    if listed := sorted({path for path in reports.split("\0") if path}):
        raise RoundCloseError(
            f"ledger-init: delivery reports already exist for {guide}: "
            f"{', '.join(listed)}; use resume --root --guide --verification --ledger "
            "with the committed ledger"
            f"; {next_step(NEXT_RESUME)}"
        )
    existing = _existing_cycle_ledgers(root, parent)
    if existing:
        raise RoundCloseError(
            f"ledger-init: Cycle plan {parent} already has an execution ledger: "
            f"{'; '.join(existing)}; retain its original record identity, never "
            "initialize a second one"
            f"; {next_step(NEXT_RESUME)}"
        )
    fields = [f"**Cycle plan:** `{parent}`"]
    predecessor: dict[str, Any] | None = None
    if cost_predecessor is not None:
        path, _, commit = cost_predecessor.rpartition("@")
        _require_sha(commit, label="ledger-init --cost-predecessor commit")
        blob = _committed_blob(
            root,
            commit,
            lifecycle_paths.committed_physical_path(root, commit, path),
            label="ledger-init/cost-predecessor",
        )
        predecessor = {
            "ledger_path": path,
            "ledger_commit": commit,
            "ledger_sha256": hashlib.sha256(blob).hexdigest(),
            "spent_rounds": _blob_spent_rounds(blob, step="ledger-init/predecessor"),
        }
        fields += [
            f"**Cost predecessor:** `{path}` at `{commit}`",
            f"**Predecessor SHA-256:** `{predecessor['ledger_sha256']}`",
        ]
    baseline = 0 if predecessor is None else int(predecessor["spent_rounds"])
    plan_stem, stamp = Path(parent).stem, _minute_stamp()
    ledger = root / CYCLE_STATE_ROOT / f"{plan_stem}-ledger-{stamp}.md"
    stages = root / CYCLE_STATE_ROOT / f"{plan_stem}-stages-{stamp}.md"
    snapshot = (
        root / EVIDENCE_ROOT / f"round-{baseline}" / f"{ledger.stem}-open-refs-0.json"
    )
    outputs = [path.relative_to(root).as_posix() for path in (ledger, stages, snapshot)]
    check = ["git", "-C", str(root), "check-ignore", "--no-index", "--", *outputs]
    ignored = subprocess.run(check, capture_output=True, text=True, check=False)
    if ignored.returncode not in (0, 1):
        detail = (ignored.stderr or ignored.stdout).strip()
        raise RoundCloseError(
            f"ledger-init/ignored: exit {ignored.returncode}: {detail}"
            f"; {next_step(shlex.join(check))}"
        )
    if ignored.returncode == 0:
        names = ", ".join(ignored.stdout.splitlines())
        # `-v` names the rule that ignores each output, which is the one to drop.
        rule = "git -C <target> check-ignore --no-index -v -- " + shlex.join(outputs)
        raise RoundCloseError(
            f"ledger-init: {names} is ignored here; the live ledger, stage table and O(0) snapshot are "
            "committed records, so stop ignoring them first"
            f"; {next_step(f'{rule}, then {NEXT_LEDGER_INIT}')}"
        )
    indexed = set(
        git(
            root, "ledger-init/index", "ls-files", "-z", "--cached", "--", *outputs
        ).split("\0")
    )
    missing = [
        directory
        for directory in (snapshot.parent, snapshot.parent.parent, ledger.parent)
        if not directory.exists()
    ]
    created: list[Path] = []
    try:
        _write_exclusive(
            ledger,
            f"# Iteration ledger — {plan_stem}\n\n"
            + "\n".join(fields)
            + f"\n\n{LEDGER_TABLE}\n",
            step="ledger-init/ledger",
        )
        created.append(ledger)
        _write_exclusive(
            stages,
            f"# Stage table — {plan_stem}\n\n**Cycle plan:** `{parent}`\n\n"
            f"{STAGE_TABLE}\n",
            step="ledger-init/stages",
        )
        created.append(stages)
        stage_row(
            stages=stages,
            guide=guide,
            implementation=STAGE_OWED,
            verification=STAGE_OWED,
            outcome=STAGE_OWED,
        )
        if not snapshot.exists():
            created.append(snapshot)
        observed = observe(
            root=root,
            ledger=ledger,
            iteration=0,
            delivery_round=baseline,
            phase="package",
            guide=guide,
            target_subset=sorted(
                {canonical_ref(ref) for ref in pointers["target_open_refs"]}
            ),
            round_cost="0",
            progress=(
                f"**ELI5:** cycle ledger opened; delivery round {baseline + 1} of "
                f"{pointers['round_bound']} not launched"
            ),
            gate="none",
            terminator="none",
            previous=None,
        )
        expected = {canonical_ref(ref) for ref in pointers["global_open_set"]}
        if set(observed["refs"]) != expected:
            raise RoundCloseError(
                "ledger-init: observed O(0) differs from the facts' global open set: "
                f"only observed {sorted(set(observed['refs']) - expected)}, only in "
                f"facts {sorted(expected - set(observed['refs']))}"
                f"; {next_step(NEXT_LEDGER_INIT)}"
            )
        preflight = replay(
            facts_file=facts_file, ledger=ledger, stages=stages, draft_root=root
        )
        staged = [path.relative_to(root).as_posix() for path in created]
        git(root, "ledger-init/stage", "add", "--", *staged)
    except BaseException:
        # A failed `git add` can leave part of its set staged: unstage exactly the
        # paths this invocation created and the index did not already hold.
        unstage = [
            relative
            for relative in (path.relative_to(root).as_posix() for path in created)
            if relative not in indexed
        ]
        if unstage:
            subprocess.run(
                ["git", "-C", str(root), "rm", "--cached", "--quiet"]
                + ["--ignore-unmatch", "--", *unstage],
                capture_output=True,
                check=False,
            )
        _remove_created(created, missing)
        raise
    return {
        "schema": "round-close-ledger-init-v1",
        "cycle_plan": parent,
        "ledger": ledger.relative_to(root).as_posix(),
        "stages": stages.relative_to(root).as_posix(),
        "snapshot": snapshot.relative_to(root).as_posix(),
        "staged": staged,
        "observation": {
            "iteration": 0,
            "delivery_round": baseline,
            "digest": observed["digest"],
            "cardinality": observed["cardinality"],
        },
        "cost_predecessor": predecessor,
        "admission": preflight["admission"],
    }


def _committed_text(root: Path, value: str) -> tuple[str, str]:
    path = artifact_file(root, value)
    physical = path.relative_to(root.resolve()).as_posix()
    typed_path = lifecycle_paths.physical_path(root, physical)
    staged = _PROSPECTIVE_GUIDE.get()
    if staged is not None and staged[0] == physical:
        return staged
    read = _head_and_status(root, physical)
    if read is None:
        head = _read_git(root, "resume/head", "rev-parse", "HEAD")
        blob = _committed_blob(
            root, head, typed_path, label="resume/committed-artifact"
        )
        status = _read_git(
            root, "resume/status", "status", "--porcelain", "--", physical
        )
    else:
        head, status = read
        blob = _committed_blob(
            root, head, typed_path, label="resume/committed-artifact"
        )
    if blob != path.read_bytes() or status:
        raise RoundCloseError(
            f"resume: {physical} has uncommitted changes"
            f"; {next_step(NEXT_COMMIT.replace('<path>', physical))}"
        )
    return physical, blob.decode("utf-8")


def _head_and_status(root: Path, physical: str) -> tuple[str, str] | None:
    """HEAD and ``physical``'s porcelain status lines, from one `git status`.

    Porcelain v2 names HEAD's commit on its `# branch.oid` header and prints one
    non-`#` line for each changed path v1 prints a line for. ``None`` — a failed
    status, an unborn branch, any other header — sends the caller to the two
    separate reads, so every refusal is still theirs, word for word.
    """
    result = subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "status",
            "--porcelain=v2",
            "--branch",
            "--no-ahead-behind",
            "--",
            physical,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    lines = result.stdout.splitlines()
    oid = next((line[13:] for line in lines if line.startswith("# branch.oid ")), "")
    if result.returncode or re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid) is None:
        return None
    return oid, "\n".join(line for line in lines if not line.startswith("#"))


def _verification_global_checks(contract: Any, text: str) -> Any:
    """Use the same evidence contract as editable-report preflight."""
    try:
        checks = report_preflight.verification_global_checks(text)
    except report_preflight.DraftError as error:
        detail, route = untail(error)
        raise RoundCloseError(
            f"resume/report-format: {detail}; {next_step(route)}"
        ) from error
    return contract.GlobalChecks(*checks)


def _verification_ivs(
    guard: Any,
    text: str,
    report: str,
    guide: str,
    aliases: Mapping[str, str] | None = None,
) -> dict[str, frozenset[str]]:
    result: dict[str, frozenset[str]] = {}
    artifact, _ = guard._artifact_from_text(report, text)
    for line in guard._finding_sections(report_preflight._visible(text)):
        cells = guard._cells(line)
        if not cells or not re.fullmatch(r"IV-\d+", cells[0]):
            continue
        cards = {
            canonical_ref(ref if "#" in ref else f"{guide}#{ref}")
            for cell in cells[1:]
            for ref in guard._naming_mentions(cell)
        }
        holistic = guard.finding_is_holistic(artifact, cells[0])
        if holistic and cards:
            raise RoundCloseError(
                f"resume: {report}#{cells[0]} mixes holistic and card bindings"
                f"; {next_step()}"
            )
        if not cards and not holistic:
            raise RoundCloseError(
                f"resume: {report}#{cells[0]} names no target card; {next_step()}"
            )
        raw = f"{canonical_ref(report)}#{cells[0]}"
        result[(aliases or {}).get(raw, raw)] = frozenset(cards)
    result.update(artifact.carried_ivs)
    return result


def _verification_iv_severities(
    contract: Any,
    guard: Any,
    text: str,
    report: str,
    aliases: Mapping[str, str] | None = None,
) -> tuple[Any, ...]:
    """Type each emitted `IV-nn` row's Severity cell; no default is assumed."""
    artifact, _ = guard._artifact_from_text(report, text)
    rows = []
    for line in guard._finding_sections(report_preflight._visible(text)):
        cells = guard._cells(line)
        if not cells or not re.fullmatch(r"IV-\d+", cells[0]):
            continue
        raw = f"{canonical_ref(report)}#{cells[0]}"
        cell = artifact.severities.get(cells[0], "")
        match = SEVERITY_CELL_RE.fullmatch(cell)
        word = match.group("word").lower() if match else ""
        word = SEVERITY_ABBREVIATIONS.get(word, word)
        if word not in {"critical", "medium", "low"}:
            raise RoundCloseError(
                f"resume: {raw} Severity cell {cell!r} is not critical, medium or low"
                f"; {next_step()}"
            )
        rows.append(
            contract.VerificationIVSeverity(
                ref=(aliases or {}).get(raw, raw),
                severity=contract.FindingSeverity(word),
            )
        )
    return tuple(rows)


def _measurement_corrections_checked(text: str) -> frozenset[str]:
    lines = report_preflight._section(
        report_preflight._visible(text), "## Repair measurement verification"
    )
    if not lines:
        return frozenset()
    guard = report_preflight._guard()
    rows = [guard._cells(line) for line in lines if line.startswith("|")]
    if not rows or rows[0] != ["Adjudication", "Outcome", "Evidence"]:
        raise RoundCloseError(
            "resume: Repair measurement verification needs Adjudication / Outcome / Evidence columns"
            f"; {next_step(NEXT_PREFLIGHT_VERIFICATION)}"
        )
    checked: set[str] = set()
    for cells in rows[2:]:
        if len(cells) != 3 or cells[1] != "checked" or not cells[2].strip():
            raise RoundCloseError(
                "resume: measurement correction needs independently checked evidence"
                f"; {next_step(NEXT_PREFLIGHT_VERIFICATION)}"
            )
        refs = guard._extract_refs(cells[0])
        if len(refs) != 1 or "#IV-" not in refs[0] or refs[0] in checked:
            raise RoundCloseError(
                "resume: measurement correction must name one unique adjudicated IV"
                f"; {next_step(NEXT_PREFLIGHT_VERIFICATION)}"
            )
        checked.add(canonical_ref(refs[0]))
    return frozenset(checked)


def _resume_package_tuple(text: str) -> dict[str, str]:
    region = _metadata_region(text)
    fields = (
        "Goal doc",
        "First guide",
        "Parent cycle",
        "Severity floor",
        "Start profile",
    )
    budget = _metadata_field(region, "Budget state")
    if budget is not None and budget != "approved":
        raise RoundCloseError(
            f"resume: budget is not approved: {budget}; {next_step()}"
        )
    values = {key: _metadata_field(region, key) for key in fields}
    if values["Severity floor"] is None:
        values["Severity floor"] = _metadata_field(region, "Severity filter")
    if any(value is None for value in values.values()):
        raise RoundCloseError(f"resume: incomplete Goal package tuple; {next_step()}")
    return {key: canonical_ref(str(value).strip("`")) for key, value in values.items()}


def attempt_measurement_corrections(
    root: Path, guide: str, head: str, text: str
) -> tuple[Any, ...]:
    """Read the repair supplement exactly as resume does for one implementation."""
    supplement = _unquoted(_field(text, "Measurement repair supplement"))
    if supplement is None or supplement == "none":
        return ()
    if head == "none":
        raise RoundCloseError(
            "resume: measurement repair supplement needs a previous verification"
            f"; {next_step()}"
        )
    from tools.round_evidence import repair_measurement_corrections

    contract = _phase_contract()
    try:
        rows = repair_measurement_corrections(
            root, guide, head, supplement, recheck_readers=False
        )
    except (OSError, ValueError) as error:
        detail, route = step_route(str(error), None)
        raise RoundCloseError(
            f"resume: measurement repair supplement: {detail}; {next_step(route)}"
        ) from error
    return tuple(contract.RepairMeasurementCorrection(**row) for row in rows)


def verification_measurement_errors(
    root: Path, text: str, *, artifact_path: str
) -> list[str]:
    """Apply resume's measurement-check rule to one verification draft."""
    standalone = report_preflight.standalone_sources(text)
    try:
        sources = report_preflight._tuple(standalone[0]) if len(standalone) == 1 else []
    except report_preflight.DraftError:
        return []
    if len(sources) != 3:
        return []
    guide, implementation, previous = sources
    contract = _phase_contract()
    try:
        if _verification_global_checks(contract, text).missing:
            return []
    except RoundCloseError:
        return []
    try:
        _attempt_path, implementation_text = _attempt_report(
            root,
            implementation,
            guide_id=canonical_ref(guide),
            previous=previous,
        )
        corrections = attempt_measurement_corrections(
            root, guide, previous or "none", implementation_text
        )
    except (RoundCloseError, OSError, ValueError):
        return []
    artifact, _ = report_preflight._guard()._artifact_from_text(artifact_path, text)
    try:
        checked = _measurement_corrections_checked(text)
        dependencies_checked = checked_dependencies(text, corrections)
    except (RoundCloseError, ValueError) as error:
        return [str(error)]
    violation = contract.measurement_check_violation(
        corrections,
        artifact.verifications,
        checked,
        dependencies_checked,
    )
    return [violation] if violation is not None else []


def _metadata_region(text: str) -> str:
    """Reader-visible package metadata in the header, Summary and Verification moment."""
    lines = report_preflight._visible(text)
    first_section = next(
        (index for index, line in enumerate(lines) if line.startswith("## ")),
        len(lines),
    )
    selected = list(lines[:first_section])
    for heading in ("## Summary", "## Verification moment"):
        starts = [index for index, line in enumerate(lines) if line == heading]
        if len(starts) > 1:
            raise RoundCloseError(
                f"package: repeated {heading[3:]} metadata section; {next_step()}"
            )
        if not starts:
            continue
        start = starts[0] + 1
        end = next(
            (
                index
                for index in range(start, len(lines))
                if lines[index].startswith("## ")
            ),
            len(lines),
        )
        selected.extend(lines[start:end])
    return "\n".join(selected)


def _metadata_field(region: str, label: str) -> str | None:
    values = [
        match.group("value").strip()
        for match in FIELD_VALUE.finditer(region)
        if match.group("label").strip() == label
    ]
    if len(values) > 1:
        raise RoundCloseError(f"package: duplicate {label} metadata; {next_step()}")
    return values[0] if values else None


def _ledger_refs(cell: str) -> frozenset[str]:
    # Legacy retained rows sometimes put a comma-separated set in one code span.
    return frozenset(re.findall(r"docs/[^,`\s|]+?\.md#[A-Z]+-\d+", cell))


def _resume_observations(
    ledger: Path,
    rows: Sequence[tuple[int, list[str]]],
    opened: frozenset[str],
    aliases: Mapping[str, str] | None = None,
    snapshots: Mapping[int, frozenset[str]] | None = None,
    prospective: int | None = None,
) -> list[dict[str, Any]]:
    """Invert exact committed deltas from O(n), then validate every prior reading.

    ``prospective`` numbers the typed row `observe` holds in memory: the replay,
    not this reading, refuses its targets with their lawful route.
    """
    columns = _table_columns(ledger, LEDGER_HEADER, step="resume/ledger")
    records = [dict(zip(columns, cells, strict=True)) for _, cells in rows]
    records.sort(key=lambda row: int(row["Iter"]))
    if [int(row["Iter"]) for row in records] != list(range(len(records))):
        raise RoundCloseError(
            f"resume: ledger observations must be continuous O(0)..O(n); {next_step()}"
        )
    derived: list[dict[str, Any]] = []
    current = opened
    aliases = aliases or {}
    # Old ledgers counted each explicitly re-emitted occurrence. Validate those
    # exact bytes/digests first; only then project identity for phase replay.
    for row in reversed(records):
        number = int(row["Iter"])
        if snapshots is not None:
            current = snapshots[number]
        left = frozenset(
            canonical_ref(ref) for ref in _ledger_refs(row["exact left(n)"])
        )
        entered = frozenset(
            canonical_ref(ref) for ref in _ledger_refs(row["exact entered(n)"])
        )
        raw_target = _ledger_refs(row["exact target subset"])
        target = frozenset(canonical_ref(ref) for ref in raw_target)
        reading = re.fullmatch(
            r"`([0-9a-f]{64})` · (\d+)", row["O(n) digest + cardinality"]
        )
        expanded = current | frozenset(
            ref for ref, origin in aliases.items() if origin in current
        )
        if reading is not None and int(reading[2]) == len(expanded):
            current = expanded
        legacy_physical = {
            lifecycle_paths.toolkit_root_spelling(ref) for ref in current
        }
        possible_digests = {
            open_set_digest(current),
            hashlib.sha256("\n".join(sorted(legacy_physical)).encode()).hexdigest(),
        }
        if target == current:
            possible_digests.add(
                hashlib.sha256("\n".join(sorted(raw_target)).encode()).hexdigest()
            )
        if (
            reading is None
            or int(reading[2]) != len(current)
            or reading[1] not in possible_digests
        ):
            refusal = f"resume: O({number}) cardinality/digest does not bind the reconstructed canonical set"
            route = None
            if snapshots is None and number == int(records[-1]["Iter"]):
                # Without retained snapshots the newest row is read against the
                # live open set, so a mismatch there is the set having moved.
                refusal += (
                    f"; the open set changed since O({number}); write "
                    f"O({number + 1}) with round_close.py observe first"
                )
                route = NEXT_OBSERVE.replace("<n>", str(number + 1))
            raise RoundCloseError(f"{refusal}; {next_step(route)}")
        typed = number == prospective
        # A typed row's targets are refused by the replay, which composes their
        # lawful route from the machine's sets; its deltas are still read here.
        if (
            (not typed and not target <= current)
            or left & current
            or not entered <= current
            or left & entered
        ):
            outside = sorted((target | entered) - current)
            left_but_still_held = sorted(left & (current | entered))
            # A committed row is mirrored by observe's pre-write replay.
            route = (
                target_subset_route(iteration=number, typed=target, open_set=current)
                if typed
                else None
            )
            raise RoundCloseError(
                f"resume: O({number}) target or deltas contradict the recorded set"
                f"; outside the set: {outside}; left but still held: "
                f"{left_but_still_held}; observe checks this --target-subset "
                f"before it writes a row; {next_step(route)}"
            )
        if number == 0 and (left or entered):
            raise RoundCloseError(
                f"resume: bootstrap observation must have no deltas; {next_step()}"
            )
        if (
            snapshots is not None
            and number
            and (
                left != snapshots[number - 1] - current
                or entered != current - snapshots[number - 1]
            )
        ):
            raise RoundCloseError(
                "resume: ledger deltas differ from retained observation snapshots"
                f"; {next_step()}"
            )
        derived.append(
            {
                "iteration": number,
                "delivery_round": int(row["Delivery round"].split()[0]),
                "phase": row["Phase"].strip(),
                "guide": canonical_ref(row["Current guide"].strip("`")),
                "open_set": current,
                "target_subset": target,
                "left": left,
                "entered": entered,
            }
        )
        current = (current - entered) | left
    ordered = list(reversed(derived))
    for index, observation in enumerate(ordered):
        for key in ("open_set", "target_subset"):
            observation[key] = frozenset(
                aliases.get(ref, ref) for ref in observation[key]
            )
        previous = ordered[index - 1]["open_set"] if index else observation["open_set"]
        observation["left"] = previous - observation["open_set"]
        observation["entered"] = observation["open_set"] - previous
    return ordered


def _historical_outcome_snapshots(
    root: Path, ledger: Path, rows: Sequence[tuple[int, list[str]]]
) -> dict[int, tuple[frozenset[str], str]]:
    """Each observation retains its own first-write bytes across EFF emissions."""
    from tools import observation_correction

    head = git(root, "resume/head", "rev-parse", "HEAD")
    ledger_path = ledger.resolve().relative_to(root).as_posix()
    snapshots: dict[int, tuple[frozenset[str], str]] = {}
    for _, row in rows:
        commit = _row_commit(root, head, ledger=ledger_path, iteration=int(row[0]))
        original = _blob_at(root, commit, ledger_path)
        if original is None:
            raise RoundCloseError(
                f"resume: observation has no committed ledger provenance; {next_step()}"
            )
        original_rows = observation_correction._rows(original.decode())
        if original_rows[int(row[0])][1] != row:
            raise RoundCloseError(
                f"resume: O({row[0]}) changed since its committed first write"
                f"; {next_step()}"
            )
        _, _, snapshot = observation_correction._snapshot(root, ledger, commit, row)
        snapshots[int(row[0])] = (
            frozenset(canonical_ref(ref) for ref in snapshot["refs"]),
            commit,
        )
    return snapshots


def _outcome_accounting(
    root: Path,
    supplied: Mapping[str, Any] | None,
    *,
    current_cycle_cost: int | None,
    ledger: str | None = None,
) -> tuple[dict[str, Any], list[str], dict[str, Any]]:
    """Retain cumulative accounting independently of transition-local pointers."""
    retained: dict[str, Any] = {
        "schema": "outcome-entering-ref-accounting-v1",
        "rows": [],
    }
    if supplied is None:
        return {}, [], retained
    if (
        set(supplied) != {"schema", "rows"}
        or supplied["schema"] != "outcome-entering-ref-accounting-v1"
        or not isinstance(supplied["rows"], list)
    ):
        raise RoundCloseError(
            "resume/outcome: unsupported entering-ref accounting"
            f"; {next_step(NEXT_RESUME_OUTCOME)}"
        )
    fields = {"subject", "prior_cycle_count", "current_cycle_cost"}
    result: dict[str, Any] = {}
    paths = set()
    contract = _phase_contract()
    for row in supplied["rows"]:
        if (
            not isinstance(row, dict)
            or set(row) != fields | {"ref", "provenance"}
            or not isinstance(row["ref"], str)
            or not re.fullmatch(r".+\.md#EFF-[0-9]+", row["ref"])
            or not isinstance(row["subject"], str)
            or not row["subject"].strip()
            or type(row["prior_cycle_count"]) is not int
            or row["prior_cycle_count"] < 0
            or type(row["current_cycle_cost"]) is not int
            or row["current_cycle_cost"] < 1
            or (
                current_cycle_cost is not None
                and row["current_cycle_cost"] != current_cycle_cost
            )
            or not isinstance(row["provenance"], list)
            or not row["provenance"]
        ):
            raise RoundCloseError(
                "resume/outcome: invalid subject/cycle/cost accounting"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        ref = canonical_ref(row["ref"])
        if ref in result:
            raise RoundCloseError(
                "resume/outcome: duplicate entering-ref accounting"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        supported: set[str] = set()
        provenance = []
        for proof in row["provenance"]:
            if (
                not isinstance(proof, dict)
                or set(proof) != {"path", "sha256", "supports", "reason"}
                or not isinstance(proof["path"], str)
                or Path(proof["path"]).is_absolute()
                or ".." in Path(proof["path"]).parts
                or not isinstance(proof["sha256"], str)
                or not isinstance(proof["supports"], list)
                or not proof["supports"]
                or any(not isinstance(field, str) for field in proof["supports"])
                or len(set(proof["supports"])) != len(proof["supports"])
                or not set(proof["supports"]) <= fields
                or not isinstance(proof["reason"], str)
                or not proof["reason"].strip()
            ):
                raise RoundCloseError(
                    "resume/outcome: invalid accounting provenance"
                    f"; {next_step(NEXT_RESUME_OUTCOME)}"
                )
            physical, text = _committed_text(root, proof["path"])
            digest_matches = (
                hashlib.sha256(text.encode()).hexdigest() == proof["sha256"]
            )
            if not digest_matches and ledger is not None and physical == ledger:
                head = git(root, "resume/head", "rev-parse", "HEAD")
                digest_matches = any(
                    hashlib.sha256(
                        _committed_blob(
                            root, commit, name, label="resume/ledger-history"
                        )
                    ).hexdigest()
                    == proof["sha256"]
                    for commit, name in _history(
                        root,
                        head,
                        lifecycle_paths.committed_physical_path(root, head, ledger),
                    )
                )
            if not digest_matches:
                raise RoundCloseError(
                    "resume/outcome: accounting provenance digest differs"
                    f"; {next_step(NEXT_RESUME_OUTCOME)}"
                )
            supported.update(proof["supports"])
            paths.add(physical)
            provenance.append(
                {
                    "path": physical,
                    "sha256": proof["sha256"],
                    "supports": sorted(proof["supports"]),
                    "reason": proof["reason"],
                }
            )
        if supported != fields:
            raise RoundCloseError(
                "resume/outcome: incomplete accounting provenance"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        result[ref] = contract.EnteringRefAccounting(
            ref=ref,
            subject=row["subject"],
            prior_cycle_count=row["prior_cycle_count"],
            current_cycle_cost=row["current_cycle_cost"],
        )
        retained["rows"].append(
            {
                "ref": ref,
                "subject": result[ref].subject,
                "prior_cycle_count": result[ref].prior_cycle_count,
                "current_cycle_cost": result[ref].current_cycle_cost,
                "provenance": sorted(provenance, key=canonical_json),
            }
        )
    retained["rows"].sort(key=lambda row: row["ref"])
    return result, sorted(paths), retained


def measured_classes(rows: Iterable[tuple[str, str, str]]) -> dict[str, str] | None:
    """Each measured finding's one class, from its `(ref, observable, class)` rows.

    A finding may carry one `## Measurements` row per distinct Observable: its
    source's Expected effects row, and an acceptance the source attaches to it.
    Its class is its one non-achieved row's class, else `achieved`, so the one
    `EFF-nn` row that carries it binds that row. Two rows with one Observable,
    or two non-achieved rows for one finding, are a duplicate: ``None``.
    """
    classes: dict[str, str] = {}
    observed: set[tuple[str, str]] = set()
    for ref, observable, found in rows:
        key = (ref, " ".join(observable.split()))
        if key in observed or found != "achieved" != classes.get(ref, "achieved"):
            return None
        observed.add(key)
        if found != "achieved" or ref not in classes:
            classes[ref] = found
    return classes


def effect_pending_refs(machine: Any) -> frozenset[str]:
    """Name every ref the replayed phase machine still holds in its effect queue."""

    return frozenset(
        ref for item in machine.outcomes.effect_pending for ref in item.refs
    )


class _ClosingOutcomeReplay:
    """Invocation-local evidence bookkeeping, never imported phase-machine state."""

    def __init__(
        self,
        root: Path,
        outcomes: Sequence[str],
        accounting: Mapping[str, Any] | None,
        ledger: str | None = None,
        *,
        replay_committed_scoped: bool = False,
    ):
        if len(set(map(canonical_ref, outcomes))) != len(outcomes):
            raise RoundCloseError(
                "resume/outcome: duplicate outcome report"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        self.root = root
        self.pending = list(outcomes)
        self.named = {canonical_ref(path) for path in outcomes}
        self.replay_committed_scoped = replay_committed_scoped
        self.auto_scoped: set[str] = set()
        self.typed, self.evidence_paths, self.retained = _outcome_accounting(
            root, accounting, current_cycle_cost=None, ledger=ledger
        )
        self.used_owners: set[str] = set()
        self.consumed: set[str] = set()
        self.scoped_emitted: set[str] = set()
        self.done: list[str] = []
        self.recoveries: list[dict[str, Any]] = []
        self.previous_commit: str | None = None

    def _populate_auto_scoped_accounting(
        self, physical: str, text: str, *, current_cycle_cost: int
    ) -> None:
        """Synthesize deterministic EFF accounting for a committed scoped report."""
        contract = _phase_contract()
        guard = report_preflight._guard()
        artifact, _ = guard._artifact_from_text(physical, text)
        if not artifact.findings:
            return
        rows_by_id: dict[str, list[str]] = {}
        for line in guard._finding_sections(report_preflight._visible(text)):
            cells = guard._cells(line)
            if cells:
                rows_by_id[cells[0]] = list(cells)
        for finding in artifact.findings:
            ref = f"{canonical_ref(physical)}#{finding}"
            if ref in self.typed:
                continue
            row = rows_by_id.get(finding)
            subject = " | ".join(row[1:]) if row and len(row) > 1 else finding
            self.typed[ref] = contract.EnteringRefAccounting(
                ref=ref,
                subject=subject,
                prior_cycle_count=0,
                current_cycle_cost=max(1, current_cycle_cost),
            )

    def replay(
        self,
        machine: Any,
        *,
        current_cycle_cost: int,
        observation_commit: str | None,
        before_commit: str | None = None,
        scoped_only: bool = False,
    ) -> None:
        contract = _phase_contract()
        group: list[str] = []
        head = machine.pointers.verification_chain_head
        for path, text in _head_texts(
            self.root,
            ("docs/audits/*.md", "docs/plumbrule/audits/*.md"),
        ).items():
            if (
                _unquoted(_field(text, "Mode")) == "not-read-recovery"
                and canonical_ref(_unquoted(_field(text, "Closing report")) or "")
                == head
                and canonical_ref(path) not in self.named
            ):
                raise RoundCloseError(
                    f"resume/outcome: committed recovery omitted from explicit replay: {path}"
                    f"; {next_step(NEXT_RESUME_OUTCOME)}"
                )
        current_head = machine.pointers.verification_chain_head
        if current_head is not None:
            target_sources = {
                ref.rpartition("#")[0] for ref in machine.terminal_target_lineage
            }
            missing_scoped: list[str] = []
            for path, text in _committed_scoped_outcomes(
                self.root, current_head
            ).items():
                source = canonical_ref(_unquoted(_field(text, "Source report")) or "")
                if source in target_sources and canonical_ref(path) not in self.named:
                    if not self.replay_committed_scoped:
                        raise RoundCloseError(
                            f"resume/outcome: committed scoped report omitted from explicit replay: {path}"
                            f"; {next_step(NEXT_RESUME_OUTCOME)}"
                        )
                    missing_scoped.append(path)
            if missing_scoped:
                head_sha = git(self.root, "resume/head", "rev-parse", "HEAD")
                ordered_scoped: list[tuple[str, str]] = [
                    (path, _adding_commit(self.root, head_sha, path))
                    for path in missing_scoped
                ]
                ordered_scoped.sort(
                    key=lambda item: (
                        sum(
                            1
                            for other_path, other_sha in ordered_scoped
                            if other_path != item[0]
                            and _is_ancestor(self.root, other_sha, item[1])
                        ),
                        item[0],
                    )
                )
                for path, _sha in ordered_scoped:
                    self.pending.append(path)
                    self.named.add(canonical_ref(path))
                    self.auto_scoped.add(canonical_ref(path))

        def flush() -> None:
            if group:
                _replay_outcome_group(
                    root=self.root,
                    machine=machine,
                    outcomes=group,
                    current_cycle_cost=current_cycle_cost,
                    observation_commit=observation_commit,
                    history=self,
                )
                group.clear()

        while self.pending:
            physical, text = _committed_text(self.root, self.pending[0])
            mode = _unquoted(_package_field(text, "Mode"))
            if scoped_only and mode != "scoped":
                break
            if (
                machine.phase is contract.Phase.VERIFY_CLEAN
                and machine.pointers.target_open_refs & machine.target_findings
                and mode != "scoped"
            ):
                break
            head_field = (
                _package_field(text, "Verification report")
                if mode == "scoped"
                else _package_field(text, "Closing report")
            )
            if (
                canonical_ref(_unquoted(head_field) or "")
                != machine.pointers.verification_chain_head
            ):
                break
            if before_commit is not None and before_commit != AFTER_HEAD:
                added = _adding_commit(
                    self.root,
                    git(self.root, "resume/head", "rev-parse", "HEAD"),
                    physical,
                )
                if (
                    added == before_commit
                    or git(
                        self.root,
                        "resume/outcome-order",
                        "merge-base",
                        added,
                        before_commit,
                    )
                    != added
                ):
                    break
            path = self.pending.pop(0)
            if _unquoted(_package_field(text, "Mode")) == "not-read-recovery":
                flush()
                _replay_not_read_recovery(
                    root=self.root,
                    machine=machine,
                    path=path,
                    observation_commit=observation_commit,
                    history=self,
                )
            elif mode == "scoped":
                flush()
                if canonical_ref(path) in self.auto_scoped:
                    self._populate_auto_scoped_accounting(
                        physical, text, current_cycle_cost=current_cycle_cost
                    )
                _replay_scoped_outcome(
                    root=self.root,
                    machine=machine,
                    path=path,
                    current_cycle_cost=current_cycle_cost,
                    observation_commit=observation_commit,
                    history=self,
                )
            else:
                group.append(path)
        flush()

    def summary(self) -> dict[str, Any]:
        if self.pending:
            raise RoundCloseError(
                "resume/outcome: closing source, head or order does not follow the reconstructed chain"
                f"; {next_step()}"
            )
        if self.consumed != self.typed.keys():
            raise RoundCloseError(
                "resume/outcome: unused entering-ref accounting"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        return {
            "replayed_outcomes": self.done,
            "outcome_evidence_paths": self.evidence_paths,
            "outcome_accounting": self.retained,
            **({"outcome_recoveries": self.recoveries} if self.recoveries else {}),
        }


def _replay_not_read_recovery(
    *,
    root: Path,
    machine: Any,
    path: str,
    observation_commit: str | None,
    history: _ClosingOutcomeReplay,
) -> None:
    """Consume one independently proved reading without inventing product work."""
    from tools.outcome_measurement_recovery import validate_report

    contract = _phase_contract()
    physical, text = _committed_text(root, path)
    added = _adding_commit(
        root, git(root, "resume/head", "rev-parse", "HEAD"), physical
    )
    for previous in (observation_commit, history.previous_commit):
        if previous is not None and previous != AFTER_HEAD:
            _require_history_order(
                root, previous, added, where="outcome recovery publication", strict=True
            )
    try:
        proof = validate_report(root, physical, text, publication_commit=added)
        if proof.owner in history.used_owners:
            raise ValueError(f"recovery needs a fresh independent owner; {next_step()}")
        if (
            canonical_ref(proof.closing_report)
            != machine.pointers.verification_chain_head
        ):
            raise ValueError(
                "recovery closing report differs from reconstructed head"
                f"; {next_step()}"
            )
        for previous in (observation_commit, history.previous_commit):
            if previous is not None and previous != AFTER_HEAD:
                _require_history_order(
                    root,
                    previous,
                    proof.measurement_commit,
                    where="outcome recovery measurement",
                )
        machine.finish_not_read_recovery(
            evidence=contract.NotReadRecoveryEvidence(
                report=canonical_ref(physical),
                source_report=canonical_ref(proof.source_report),
                exact_refs=frozenset(map(canonical_ref, proof.effect_refs)),
                achieved_refs=frozenset(map(canonical_ref, proof.achieved_refs)),
                original_classes=tuple(
                    (canonical_ref(ref), classification)
                    for ref, classification in proof.original_classes
                ),
                evidence_digest=proof.evidence_digest,
                measurement_cost_seconds=proof.measurement_cost_seconds,
                owner=proof.owner,
            )
        )
    except (ValueError, contract.ContractViolation) as error:
        detail, route = step_route(str(error), None)
        raise RoundCloseError(
            f"resume/outcome recovery: {detail}; {next_step(route)}"
        ) from error
    history.used_owners.add(proof.owner)
    history.previous_commit = added
    history.done.append(physical)
    # Protected terminal source packets carry Markdown originals. The recovery
    # report embeds both complete measurements and binds the supplemental raw
    # files; keep those raw paths in the recovery summary, not its source packet.
    history.evidence_paths = sorted(
        set(history.evidence_paths)
        | {physical}
        | {path for path in proof.evidence_paths if Path(path).suffix.lower() == ".md"}
    )
    history.recoveries.append(
        {
            "report": physical,
            "source_report": proof.source_report,
            "effect_refs": sorted(proof.effect_refs),
            "achieved_refs": sorted(proof.achieved_refs),
            "owner": proof.owner,
            "measurement_commit": proof.measurement_commit,
            "measurement_cost_seconds": proof.measurement_cost_seconds,
            "evidence_digest": proof.evidence_digest,
            "evidence_paths": list(proof.evidence_paths),
        }
    )


def _replay_scoped_outcome(
    *,
    root: Path,
    machine: Any,
    path: str,
    current_cycle_cost: int,
    observation_commit: str | None,
    history: _ClosingOutcomeReplay,
) -> None:
    """Replay one scoped measurement at its accepted verification boundary."""
    contract = _phase_contract()
    guard = report_preflight._guard()
    physical, text = _committed_text(root, path)
    head = git(root, "resume/head", "rev-parse", "HEAD")
    added = _adding_commit(root, head, physical)
    if history.previous_commit is not None:
        _require_history_order(
            root,
            history.previous_commit,
            added,
            where="scoped outcome publication",
            strict=True,
        )
    verification_report = machine.pointers.verification_chain_head
    if verification_report is None:
        raise RoundCloseError(
            f"resume/outcome: scoped report has no accepted verification; {next_step()}"
        )
    # The pointer is a folded identity; the Git history read takes its file.
    verification_path, verification_text = _committed_text(root, verification_report)
    verification_commit = _adding_commit(root, head, verification_path)
    fields = {
        key: _unquoted(_package_field(text, key))
        for key in ("Source report", "Mode", "Verification report", "Guide")
    }
    closing_field = _package_field(text, "Closing report")
    commit_value = _package_field(text, "Commit") or ""
    commits = re.findall(r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", commit_value)
    if (
        fields["Mode"] != "scoped"
        or not fields["Source report"]
        or canonical_ref(fields["Verification report"] or "")
        != canonical_ref(verification_report)
        or closing_field is None
        or _unquoted(closing_field) != "none — scoped"
        or canonical_ref(fields["Guide"] or "")
        != canonical_ref(machine.pointers.current_guide)
        or len(commits) != 1
    ):
        raise RoundCloseError(
            f"resume/outcome: scoped source, head, mode or commit differ; {next_step()}"
        )
    measurement_commit = commits[0]
    if (
        git(
            root,
            "resume/scoped-measurement",
            "rev-parse",
            "--verify",
            f"{measurement_commit}^{{commit}}",
        )
        != measurement_commit
    ):
        raise RoundCloseError(
            f"resume/outcome: scoped measurement commit is unavailable; {next_step()}"
        )
    _require_history_order(
        root,
        verification_commit,
        measurement_commit,
        where="scoped verification/measurement",
    )
    _require_history_order(
        root,
        measurement_commit,
        added,
        where="scoped measurement/publication",
        strict=True,
    )
    source_report = canonical_ref(fields["Source report"])
    _, source_text = _committed_text(root, source_report)
    source_artifact, _ = guard._artifact_from_text(source_report, source_text)
    source_ids = {
        cells[0]
        for line in guard._finding_sections(report_preflight._visible(source_text))
        if (cells := guard._cells(line))
    }
    raw_refs = BACKTICKED.findall(_package_field(text, "Scoped findings") or "")
    finding_refs = frozenset(canonical_ref(ref) for ref in raw_refs)
    if (
        not finding_refs
        or len(finding_refs) != len(raw_refs)
        or any(
            ref.rpartition("#")[0] != source_report
            or ref.rpartition("#")[2] not in source_ids
            for ref in finding_refs
        )
        or source_artifact.errors
    ):
        raise RoundCloseError(
            "resume/outcome: scoped findings differ from their source report"
            f"; {next_step()}"
        )
    guide_path, guide_text = _committed_text(root, machine.pointers.current_guide)
    guide_artifact, _ = guard._artifact_from_text(guide_path, guide_text)
    verification_artifact, _ = guard._artifact_from_text(
        verification_path, verification_text
    )
    card_sources = {
        card.key: frozenset(map(canonical_ref, card.sources))
        for card in guide_artifact.cards
    }
    verification_rows = {
        card: contract.CardOutcome(outcome)
        for card, outcome in verification_artifact.verifications.items()
    }
    if (
        guide_artifact.errors
        or verification_artifact.errors
        or not card_sources
        or set(card_sources) != set(machine.target_cards)
        or set(verification_rows) != set(machine.target_cards)
    ):
        raise RoundCloseError(
            f"resume/outcome: scoped card evidence is incomplete; {next_step()}"
        )
    card_evidence = _package_field(text, "Scoped card evidence") or ""
    if not card_evidence:
        raise RoundCloseError(
            f"resume/outcome: scoped card evidence is missing; {next_step()}"
        )
    # The refs below are folded identities; fold the report's written spellings too.
    card_evidence = BACKTICKED.sub(
        lambda match: f"`{canonical_ref(match[1])}`", card_evidence
    )
    from tools import round_evidence, tier_honouring

    card_sections = round_evidence.card_sections(guide_text)
    table_claim = re.fullmatch(
        r"all (?P<count>\d+|one|two|three|four|five|six|seven|eight|nine|ten) exact covering cards? (?P<verb>are|is) explicitly verified in the current report; the complete declared scopes are recorded below\.",
        card_evidence,
        re.IGNORECASE,
    )
    if table_claim is None:
        for ref in finding_refs:
            covering = [card for card, refs in card_sources.items() if ref in refs]
            if not covering:
                raise RoundCloseError(
                    f"resume/outcome: scoped finding has no covering card: {ref}"
                    f"; {next_step()}"
                )
            if ref not in card_evidence:
                raise RoundCloseError(
                    f"resume/outcome: scoped card evidence omits {ref}; {next_step()}"
                )
            for card in covering:
                position = card_evidence.find(card)
                next_positions = [
                    card_evidence.find(other, position + len(card))
                    for other in covering
                    if other != card
                    and card_evidence.find(other, position + len(card)) >= 0
                ]
                evidence_end = min(next_positions, default=len(card_evidence))
                card_claim = card_evidence[position:evidence_end]
                declared_paths = round_evidence.card_declared_paths(
                    card_sections.get(
                        tier_honouring.normalise_card(card.rpartition("#")[2]), ""
                    )
                )
                # The admission's own rule: `verified` here, or `not checked`
                # here and named by the replay's unchanged-scope evidence.
                if (
                    not (
                        verification_rows.get(card) is contract.CardOutcome.VERIFIED
                        or card in machine.unchanged_scope_cards
                    )
                    or "verified" not in card_claim.casefold()
                    or any(declared not in card_evidence for declared in declared_paths)
                ):
                    raise RoundCloseError(
                        f"resume/outcome: scoped card evidence does not prove {card} verified in declared scope"
                        f"; {next_step()}"
                    )
    else:
        count_words = dict(
            zip(
                (
                    "zero",
                    "one",
                    "two",
                    "three",
                    "four",
                    "five",
                    "six",
                    "seven",
                    "eight",
                    "nine",
                    "ten",
                ),
                range(11),
                strict=True,
            )
        )
        claimed_count = (
            int(table_claim.group("count"))
            if table_claim.group("count").isdigit()
            else count_words[table_claim.group("count").casefold()]
        )
        if (table_claim.group("verb").casefold() == "is") != (claimed_count == 1):
            raise RoundCloseError(
                "resume/outcome: declared scope evidence claim has inconsistent card count"
                f"; {next_step()}"
            )
        visible_lines = report_preflight._visible(text)
        heading = "### Declared scope evidence"
        headings = [
            i for i, line in enumerate(visible_lines) if line.strip() == heading
        ]
        if len(headings) != 1:
            raise RoundCloseError(
                "resume/outcome: scoped card evidence needs one Declared scope evidence table"
                f"; {next_step()}"
            )
        start = headings[0] + 1
        end = next(
            (
                i
                for i in range(start, len(visible_lines))
                if re.match(r"^#{1,3} ", visible_lines[i].lstrip())
            ),
            len(visible_lines),
        )
        table = [
            line for line in visible_lines[start:end] if line.lstrip().startswith("|")
        ]
        if len(table) < 3:
            raise RoundCloseError(
                "resume/outcome: Declared scope evidence table is missing or ambiguous"
                f"; {next_step()}"
            )
        expected_header = [
            "Finding",
            "Covering card",
            "Current verification",
            "Files",
            "New files",
        ]
        header_cells = guard._cells(table[0])
        delimiter_cells = guard._cells(table[1])
        if (
            header_cells != expected_header
            or len(delimiter_cells) != len(expected_header)
            or any(re.fullmatch(r":?-+:?", cell) is None for cell in delimiter_cells)
        ):
            raise RoundCloseError(
                "resume/outcome: Declared scope evidence table has an invalid schema"
                f"; {next_step()}"
            )
        expected_pairs = {
            (ref, card)
            for ref in finding_refs
            for card, refs in card_sources.items()
            if ref in refs
        }
        verification_commit_value = _package_field(verification_text, "Commit") or ""
        declared_verification_commits = re.findall(
            r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])",
            verification_commit_value,
        )
        if len(declared_verification_commits) != 1:
            raise RoundCloseError(
                "resume/outcome: verification report has no exact measured commit"
                f"; {next_step()}"
            )
        declared_verification_commit = declared_verification_commits[0]
        table_pairs: set[tuple[str, str]] = set()
        table_cards: set[str] = set()
        for line in table[2:]:
            cells = guard._cells(line)
            if len(cells) != len(expected_header):
                raise RoundCloseError(
                    "resume/outcome: Declared scope evidence table has an invalid row"
                    f"; {next_step()}"
                )
            finding_match = re.fullmatch(r"`([^`]+)`", cells[0])
            card_match = re.fullmatch(r"`([^`]+)`", cells[1])
            verification_match = re.fullmatch(
                r"`([^`]+)`: explicit `([^`]+)` at `([^`]+)`", cells[2]
            )
            if (
                finding_match is None
                or card_match is None
                or verification_match is None
            ):
                raise RoundCloseError(
                    "resume/outcome: Declared scope evidence table has ambiguous refs"
                    f"; {next_step()}"
                )
            finding = finding_match.group(1)
            card = card_match.group(1)
            pair = (canonical_ref(finding), canonical_ref(card))
            card_id = pair[1].rpartition("#")[2]
            verification_ref = canonical_ref(verification_match.group(1))
            outcome = verification_match.group(2)
            verification_sha = verification_match.group(3)
            scope_body = card_sections.get(tier_honouring.normalise_card(card_id), "")
            scope_match = re.search(
                r"^#### Scope$(.*?)(?=^#{1,4} |\Z)",
                scope_body,
                re.MULTILINE | re.DOTALL,
            )
            scope_text = scope_match.group(1) if scope_match is not None else ""
            files_rows = re.findall(r"^- Files:(.*)$", scope_text, re.MULTILINE)
            new_files_rows = re.findall(r"^- New files:(.*)$", scope_text, re.MULTILINE)
            if len(files_rows) != 1 or len(new_files_rows) > 1:
                raise RoundCloseError(
                    "resume/outcome: guide has ambiguous declared scope paths"
                    f"; {next_step()}"
                )
            declared_paths = BACKTICKED.findall(" ".join(files_rows + new_files_rows))
            if len(declared_paths) != len(set(declared_paths)):
                raise RoundCloseError(
                    "resume/outcome: guide has duplicate declared scope paths"
                    f"; {next_step()}"
                )
            expected_files = re.sub(r"`", "", files_rows[0]).strip()
            expected_new_files = (
                re.sub(r"`", "", new_files_rows[0]).strip()
                if new_files_rows
                else "none"
            )
            table_files = re.sub(r"`", "", cells[3]).strip()
            table_new_files = re.sub(r"`", "", cells[4]).strip()
            if (
                pair in table_pairs
                or verification_ref != canonical_ref(f"{verification_report}#{card_id}")
                or outcome != "verified"
                or verification_sha != declared_verification_commit
                or verification_rows.get(pair[1]) is not contract.CardOutcome.VERIFIED
                or table_files != expected_files
                or table_new_files != expected_new_files
            ):
                raise RoundCloseError(
                    "resume/outcome: Declared scope evidence contradicts the scoped report or guide"
                    f"; {next_step()}"
                )
            table_pairs.add(pair)
            table_cards.add(pair[1])
        if table_pairs != expected_pairs or len(table_cards) != claimed_count:
            raise RoundCloseError(
                "resume/outcome: Declared scope evidence does not cover the exact scoped cards"
                f"; {next_step()}"
            )
    _, _, measurement_rows = _register_rows(
        report_preflight._section(report_preflight._visible(text), "## Measurements"),
        "| Finding |",
        step="resume/scoped-measurements",
    )
    triples = []
    for _, row in measurement_rows:
        if (
            len(row) < 6
            or not all(row[:6])
            or row[1].strip("* `") not in {"achieved", "A", "B", "C", "not read"}
        ):
            raise RoundCloseError(
                "resume/outcome: incomplete or unsupported scoped measurement"
                f"; {next_step()}"
            )
        triples.append((canonical_ref(row[0].strip("`")), row[2], row[1].strip("* `")))
    measured = measured_classes(triples)
    if measured is None:
        raise RoundCloseError(
            f"resume/outcome: duplicate scoped measurement; {next_step()}"
        )
    if set(measured) != set(finding_refs):
        raise RoundCloseError(
            "resume/outcome: scoped measurements must cover exactly scoped findings"
            f"; {next_step()}"
        )
    artifact, _ = guard._artifact_from_text(physical, text)
    if artifact.errors or any(
        not re.fullmatch(r"EFF-\d+", finding) for finding in artifact.findings
    ):
        raise RoundCloseError(
            f"resume/outcome: scoped findings section is invalid; {next_step()}"
        )
    outstanding = {ref for ref, result in measured.items() if result != "achieved"}
    emitted = tuple(
        f"{canonical_ref(physical)}#{finding}" for finding in artifact.findings
    )
    if observation_commit is not None and observation_commit != AFTER_HEAD:
        _require_history_order(
            root,
            observation_commit,
            added,
            where="scoped outcome observation",
            strict=True,
        )
    carried: set[str] = set()
    if emitted:
        _, _, effect_rows = _register_rows(
            report_preflight._section(report_preflight._visible(text), "## Findings"),
            "| ID |",
            step="resume/scoped-effects",
        )
        found: set[str] = set()
        for _, row in effect_rows:
            refs = (
                {canonical_ref(ref) for ref in BACKTICKED.findall(row[3])}
                if len(row) >= 7
                else set()
            )
            if (
                len(row) < 7
                or not all(row[:7])
                or row[0] not in artifact.findings
                or row[0] in found
                or not refs
                or not refs <= outstanding
                or refs & carried
                or any(measured[ref] != row[1].strip("* `") for ref in refs)
            ):
                raise RoundCloseError(
                    "resume/outcome: scoped EFF mapping differs from measurements"
                    f"; {next_step()}"
                )
            found.add(row[0])
            carried.update(refs)
        if found != set(artifact.findings):
            raise RoundCloseError(
                f"resume/outcome: scoped EFF mapping is incomplete; {next_step()}"
            )
    if carried != outstanding or not set(emitted) <= history.typed.keys():
        raise RoundCloseError(
            f"resume/outcome: scoped EFF accounting is missing; {next_step()}"
        )
    if any(
        history.typed[ref].current_cycle_cost != current_cycle_cost for ref in emitted
    ):
        raise RoundCloseError(
            f"resume/outcome: scoped EFF cycle cost differs; {next_step()}"
        )
    payload, errors = report_preflight.admission_payload(text)
    if (
        payload is None
        or errors
        or validate_record_bytes(
            payload,
            root=root,
            committed=CommittedReport(path=physical, data=text.encode()),
        )
    ):
        raise RoundCloseError(
            "resume/outcome: protected independent admission is missing or invalid"
            f"; {next_step()}"
        )
    _, verification = _committed_text(root, verification_report)
    verification_payload, verification_errors = report_preflight.admission_payload(
        verification
    )
    if verification_payload is None or verification_errors:
        raise RoundCloseError(
            f"resume/outcome: scoped verification admission is missing; {next_step()}"
        )
    used_owners = history.used_owners | set(
        report_preflight.launch_identities(verification_payload).values()
    )
    identities = report_preflight.launch_identities(payload)
    if report_preflight.unfresh_launch_identities(identities, used_owners):
        raise RoundCloseError(
            f"resume/outcome: outcome needs a fresh independent owner; {next_step()}"
        )
    try:
        admission = machine.begin_scoped_outcome(
            source_report=source_report,
            verification_report=canonical_ref(verification_report),
            measurement_commit=measurement_commit,
            outcome_report=canonical_ref(physical),
            finding_refs=finding_refs,
            card_sources=card_sources,
        )
        machine.finish_scoped_outcome(
            admission=admission,
            measured_refs=frozenset(measured),
            achieved_refs=frozenset(
                ref for ref, result in measured.items() if result == "achieved"
            ),
            emitted_effect_refs=emitted,
            entering_ref_accounting=tuple(history.typed[ref] for ref in emitted),
        )
    except contract.ContractViolation as error:
        detail, route = untail(error)
        raise RoundCloseError(
            f"resume/scoped outcome: {detail}; {next_step(route)}"
        ) from error
    history.used_owners.update(identities.values())
    history.previous_commit = added
    history.done.append(physical)
    history.consumed.update(emitted)
    history.scoped_emitted.update(emitted)
    history.evidence_paths = sorted(set(history.evidence_paths) | {physical})


def replay_closing_outcomes(
    *,
    root: Path,
    machine: Any,
    outcomes: Sequence[str],
    accounting: Mapping[str, Any] | None,
    current_cycle_cost: int,
    observation_commit: str | None,
) -> dict[str, Any]:
    """Replay independently admitted closing reports through the ordinary queue."""
    history = _ClosingOutcomeReplay(root, outcomes, accounting)
    history.replay(
        machine,
        current_cycle_cost=current_cycle_cost,
        observation_commit=observation_commit,
    )
    return history.summary()


def _replay_outcome_group(
    *,
    root: Path,
    machine: Any,
    outcomes: Sequence[str],
    current_cycle_cost: int,
    observation_commit: str | None,
    history: _ClosingOutcomeReplay,
) -> None:
    typed = history.typed
    if machine.phase is _phase_contract().Phase.BLOCKED:
        raise RoundCloseError(
            f"resume: a {machine.terminal_reason} stop cannot consume closing outcomes"
            f"; {next_step(NEXT_TERMINAL)}"
        )
    named = history.named
    committed_closing = _committed_closing_outcomes(
        root, machine.pointers.verification_chain_head
    )
    closing_sources = {
        canonical_ref(path): canonical_ref(
            _unquoted(_field(text, "Source report")) or ""
        )
        for path, text in committed_closing.items()
    }
    named_sources = {
        source for path, source in closing_sources.items() if path in named
    }
    pending_sources = set(machine.outcomes.root_pending) | {
        item.source_report for item in machine.outcomes.effect_pending
    }
    guard = report_preflight._guard()
    for path, text in committed_closing.items():
        path_id = canonical_ref(path)
        source = closing_sources[path_id]
        if (
            source in pending_sources
            and path_id not in named
            and (
                source not in named_sources
                or guard._artifact_from_text(path, text)[0].findings
            )
        ):
            raise RoundCloseError(
                f"resume/outcome: committed closing report omitted from explicit replay: {path}"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
    if machine.phase is _phase_contract().Phase.VERIFY_CLEAN:
        machine.enter_outcome()
    elif machine.phase is not _phase_contract().Phase.OUTCOME:
        raise RoundCloseError(
            "resume/outcome: ordinary report has no admitted outcome queue"
            f"; {next_step()}"
        )
    head = git(root, "resume/head", "rev-parse", "HEAD")
    _, verification = _committed_text(root, machine.pointers.verification_chain_head)
    payload, errors = report_preflight.admission_payload(verification)
    if payload is None or errors:
        raise RoundCloseError(
            f"resume/outcome: closing verification admission is missing; {next_step()}"
        )
    history.used_owners.update(report_preflight.launch_identities(payload).values())
    used_owners = history.used_owners
    consumed, done = history.consumed, history.done
    previous_commit = history.previous_commit
    for path in outcomes:
        physical, text = _committed_text(root, path)
        added = _adding_commit(root, head, physical)
        if any(
            earlier is not None
            and (
                added == earlier
                or git(root, "resume/outcome-order", "merge-base", earlier, added)
                != earlier
            )
            for earlier in (observation_commit, previous_commit)
            if earlier is not None and earlier != AFTER_HEAD
        ):
            raise RoundCloseError(
                "resume/outcome: report precedes its observation or prior outcome"
                f"; {next_step()}"
            )
        if machine.outcomes.empty:
            raise RoundCloseError(
                f"resume/outcome: no queued root or effect source is left for {path}; "
                "omit it from --outcome"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        history.previous_commit = added
        next_source = (
            machine.outcomes.root_pending[0]
            if machine.outcomes.root_pending
            else machine.outcomes.effect_pending[0].source_report
        )
        scoped_results = [
            result
            for result in machine.scoped_outcomes
            if any(
                ref.rpartition("#")[0] == next_source
                for ref in result.measured_refs & result.achieved_refs
            )
        ]
        scope_changes = scoped_scope_changes(
            root,
            machine.pointers.current_guide,
            [result.admission for result in scoped_results],
            machine.pointers.verification_chain_head,
        )
        source = machine.begin_next_outcome(
            machine.pointers.verification_chain_head,
            scope_changes=scope_changes,
        )
        artifact, _ = guard._artifact_from_text(physical, text)
        source_report = closing_sources.get(canonical_ref(physical))
        if source_report is None:
            source_report = canonical_ref(
                _unquoted(_package_field(text, "Source report")) or ""
            )
        fields = {
            key: _unquoted(_package_field(text, key))
            for key in ("Closing report", "Mode")
        }
        if (
            fields["Mode"] != "closing"
            or source_report != source
            or canonical_ref(fields["Closing report"] or "")
            != machine.pointers.verification_chain_head
            or artifact.errors
            or any(
                not re.fullmatch(r"EFF-\d+", finding) for finding in artifact.findings
            )
        ):
            raise RoundCloseError(
                "resume/outcome: closing source, head, mode or findings differ"
                f"; {next_step()}"
            )
        _, _, rows = _register_rows(
            report_preflight._section(
                report_preflight._visible(text), "## Measurements"
            ),
            "| Finding |",
            step="resume/outcome-measurements",
        )
        triples = []
        for _, row in rows:
            if (
                len(row) < 6
                or not all(row[:6])
                or row[1].strip("* `") not in {"achieved", "A", "B", "C", "not read"}
            ):
                raise RoundCloseError(
                    "resume/outcome: incomplete or unsupported measurement"
                    f"; {next_step()}"
                )
            triples.append(
                (canonical_ref(row[0].strip("`")), row[2], row[1].strip("* `"))
            )
        measured = measured_classes(triples)
        if measured is None:
            raise RoundCloseError(
                f"resume/outcome: duplicate measured finding; {next_step()}"
            )
        scope = machine.current_closing_scope
        required = (
            set(scope.fresh_refs)
            if scope is not None
            else {
                ref
                for ref in machine.terminal_target_lineage
                if ref.rpartition("#")[0] == source
            }
        )
        measured_refs = set(measured)
        if scope is None:
            trailers = guard._inline_repair_trailers(
                git(
                    root,
                    "resume/outcome-inline-repair-trailers",
                    "log",
                    "-z",
                    "--fixed-strings",
                    f"--grep={guard.INLINE_REPAIR_TRAILER}:",
                    guard.INLINE_REPAIR_FORMAT,
                    "--end-of-options",
                    added,
                )
            )
            admitted = required | {
                ref
                for refs in trailers.values()
                for ref in refs
                if ref.rpartition("#")[0] == source
            }
            matches = required <= measured_refs <= admitted
        else:
            matches = measured_refs == required
        if not matches:
            raise RoundCloseError(
                (
                    "resume/outcome: measurements must cover exactly the source findings"
                    if scope is None
                    else "resume/outcome: closing outcome must measure exactly the scope's fresh refs"
                )
                + f"; {next_step()}"
            )
        if scope is not None:
            reused_header = (
                "| Finding | Scoped report | Named measured commit | "
                "Covering cards and declared scope | Scope-change evidence |"
            )
            visible = report_preflight._visible(text)
            reused_heading = "## Reused scoped achievements (closing only)"
            if scope.reused:
                _, _, reused_rows = _register_rows(
                    report_preflight._section(visible, reused_heading),
                    reused_header,
                    step="resume/outcome-reused-scoped",
                )
            else:
                section = report_preflight._section(visible, reused_heading)
                if any(line.startswith(reused_header) for line in section):
                    _, _, reused_rows = _register_rows(
                        section,
                        reused_header,
                        step="resume/outcome-reused-scoped",
                    )
                else:
                    reused_rows = []
            seen_reused: set[str] = set()
            expected_reused = {row.finding_ref: row for row in scope.reused}
            _, guide_text = _committed_text(root, machine.pointers.current_guide)
            from tools import round_evidence, tier_honouring

            scope_sections = round_evidence.card_sections(guide_text)
            for _, row in reused_rows:
                if len(row) != 5 or not all(row):
                    raise RoundCloseError(
                        "resume/outcome: incomplete reused scoped achievement"
                        f"; {next_step()}"
                    )
                ref = canonical_ref(row[0].strip("`"))
                expected_reuse = expected_reused.get(ref)
                if expected_reuse is None or ref in seen_reused:
                    raise RoundCloseError(
                        "resume/outcome: reused scoped achievements differ from the scope's reused refs"
                        f"; {next_step()}"
                    )
                report_refs = list(map(canonical_ref, BACKTICKED.findall(row[1])))
                commit_refs = BACKTICKED.findall(row[2])
                evidence_refs = set(BACKTICKED.findall(row[3]))
                card_refs = {
                    canonical_ref(value)
                    for value in evidence_refs
                    if re.search(r"#IMPL-\d+", value)
                }
                if (
                    report_refs != [expected_reuse.outcome_report]
                    or commit_refs != [expected_reuse.measurement_commit]
                    or card_refs != set(expected_reuse.cards)
                    or any(
                        declared not in row[3]
                        for card in expected_reuse.cards
                        for declared in round_evidence.card_declared_paths(
                            scope_sections.get(
                                tier_honouring.normalise_card(card.rpartition("#")[2]),
                                "",
                            )
                        )
                    )
                ):
                    raise RoundCloseError(
                        "resume/outcome: reused scoped evidence differs from its admitted report"
                        f"; {next_step()}"
                    )
                seen_reused.add(ref)
            if seen_reused != set(expected_reused):
                raise RoundCloseError(
                    "resume/outcome: reused scoped achievements must equal the scope's reused refs"
                    f"; {next_step()}"
                )
        outstanding = {
            ref
            for ref, classification in measured.items()
            if classification != "achieved"
        }
        carried: set[str] = set()
        emitted = tuple(
            f"{canonical_ref(physical)}#{finding}" for finding in artifact.findings
        )
        if emitted:
            _, _, findings = _register_rows(
                report_preflight._section(
                    report_preflight._visible(text), "## Findings"
                ),
                "| ID |",
                step="resume/outcome-effects",
            )
            found = set()
            for _, row in findings:
                refs = (
                    {canonical_ref(ref) for ref in BACKTICKED.findall(row[3])}
                    if len(row) >= 7
                    else set()
                )
                if (
                    len(row) < 7
                    or not all(row[:7])
                    or row[0] not in artifact.findings
                    or row[0] in found
                    or not refs
                    or not refs <= outstanding
                    or refs & carried
                    or any(measured[ref] != row[1].strip("* `") for ref in refs)
                ):
                    raise RoundCloseError(
                        "resume/outcome: EFF mapping differs from non-achieved measurements"
                        f"; {next_step()}"
                    )
                found.add(row[0])
                carried.update(refs)
            if found != set(artifact.findings):
                raise RoundCloseError(
                    f"resume/outcome: omitted EFF mapping; {next_step()}"
                )
        if carried != outstanding or not set(emitted) <= typed.keys():
            raise RoundCloseError(
                "resume/outcome: omitted EFF or missing entering-ref accounting; "
                "pass --outcome-accounting <file> holding an "
                "outcome-entering-ref-accounting-v1 row for every entering ref"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        if any(typed[ref].current_cycle_cost != current_cycle_cost for ref in emitted):
            raise RoundCloseError(
                "resume/outcome: invalid subject/cycle/cost accounting at emission"
                f"; {next_step(NEXT_RESUME_OUTCOME)}"
            )
        payload, errors = report_preflight.admission_payload(text)
        if (
            payload is None
            or errors
            or validate_record_bytes(
                payload,
                root=root,
                committed=CommittedReport(path=physical, data=text.encode()),
            )
        ):
            raise RoundCloseError(
                "resume/outcome: protected independent admission is missing or invalid"
                f"; {next_step()}"
            )
        identities = report_preflight.launch_identities(payload)
        if report_preflight.unfresh_launch_identities(identities, used_owners):
            raise RoundCloseError(
                "resume/outcome: outcome needs a fresh independent owner"
                f"; {next_step()}"
            )
        used_owners.update(identities.values())
        machine.finish_outcome(
            outcome_report=canonical_ref(physical),
            emitted_effect_refs=emitted,
            entering_ref_accounting=tuple(typed[ref] for ref in emitted),
            measured_refs=frozenset(measured),
        )
        consumed.update(emitted)
        done.append(physical)


def _committed_closing_outcomes(root: Path, closing_head: str) -> dict[str, str]:
    """Committed closing outcome reports measuring ``closing_head``, by path.

    The one reader of "which closing outcomes already exist at this head": the
    replay's omitted-report refusal and the draft owner check both consume it.
    """
    return {
        path: text
        for path, text in _head_texts(root, OUTCOME_REPORT_PATTERNS).items()
        if _unquoted(_field(text, "Mode")) == "closing"
        and canonical_ref(_unquoted(_field(text, "Closing report")) or "")
        == closing_head
    }


def _committed_scoped_outcomes(root: Path, verification: str) -> dict[str, str]:
    """Scoped outcomes admitted by one exact verification report."""
    return {
        path: text
        for path, text in _head_texts(root, OUTCOME_REPORT_PATTERNS).items()
        if _unquoted(_field(text, "Mode")) == "scoped"
        and canonical_ref(_unquoted(_field(text, "Verification report")) or "")
        == canonical_ref(verification)
    }


def scoped_scope_changes(
    root: Path, guide: str, admissions: Sequence[Any], closing_head: str
) -> tuple[Any, ...]:
    """Derive scoped-card changes from each measurement to the closing verification."""
    root = root.resolve()
    contract = _phase_contract()
    guide_path, guide_text = _committed_text(root, guide)
    closing_path, _ = _committed_text(root, closing_head)
    head = git(root, "resume/scoped-scope-head", "rev-parse", "HEAD")
    closing_commit = _adding_commit(root, head, closing_path)
    from tools import round_evidence

    sections = round_evidence.card_sections(guide_text)
    section_cache: dict[str, Mapping[str, str]] = {}
    rows: list[Any] = []
    for admission in admissions:
        measured_commit = admission.measurement_commit
        _require_history_order(
            root,
            measured_commit,
            closing_commit,
            where="scoped measurement/closing verification",
        )
        covered_cards = {
            card
            for card, refs in admission.card_sources
            if refs & admission.finding_refs
        }
        if not covered_cards:
            raise RoundCloseError(
                f"resume/outcome: scoped report has no covering cards: {admission.outcome_report}"
                f"; {next_step()}"
            )
        rows.append(
            contract.ScopedScopeChange(
                outcome_report=admission.outcome_report,
                measurement_commit=measured_commit,
                closing_verification_report=canonical_ref(closing_path),
                changed_declared_scope=frozenset(
                    _changed_declared_scope(
                        root,
                        sections,
                        covered_cards,
                        measured_commit,
                        closing_commit,
                        section_cache=section_cache,
                    )
                ),
            )
        )
    return tuple(rows)


def _changed_declared_scope(
    root: Path,
    sections: Mapping[str, str],
    cards: Iterable[str],
    start: str,
    end: str,
    *,
    section_cache: dict[str, Mapping[str, str]] | None = None,
) -> set[str]:
    """The card re-measurement rule: cards whose declared scope changed in start..end.

    A card's scope is its own `- Files:` and `- New files:` paths (a trailing `/`
    covers a directory); ``sections`` holds each card body by its normalised id.
    """
    from tools import round_evidence, tier_honouring

    changed = set(
        run_step(
            "resume/scoped-scope-diff",
            [
                "git",
                "-C",
                str(root),
                "diff",
                "--name-only",
                "-z",
                "--no-renames",
                start,
                end,
            ],
        ).split("\0")
    ) - {""}
    cache = section_cache if section_cache is not None else {}
    affected: set[str] = set()
    for card in cards:
        guide, separator, card_id = card.rpartition("#")
        card_sections = sections
        if separator:
            guide = canonical_ref(guide)
            if guide not in cache:
                _physical, guide_text = _committed_text(root, guide)
                cache[guide] = round_evidence.card_sections(guide_text)
            card_sections = cache[guide]
        declared_paths = round_evidence.card_scope_paths(
            card_sections.get(tier_honouring.normalise_card(card_id), "")
        )
        if any(
            path == declared or (declared.endswith("/") and path.startswith(declared))
            for path in changed
            for declared in declared_paths
        ):
            affected.add(card)
    return affected


def _measured_commit(verification_text: str) -> str | None:
    """The commit a verification report says it measured, when it names one."""
    match = re.match(
        r"`?([0-9a-f]{40})(?:`|\s|$)", _field(verification_text, "Commit") or ""
    )
    return match[1] if match else None


def _unchanged_scope_evidence(
    contract: Any,
    root: Path,
    guide_text: str,
    report: str,
    measured_commit: str | None,
    rows: Mapping[str, str],
    cumulative: Mapping[str, Any],
    last_verified: Mapping[str, tuple[str, str | None]],
) -> tuple[Any, ...]:
    """The scoped-admission predicate's `not checked` half, as typed evidence.

    A card is admissible for a scoped outcome when its current verification row
    is `verified`. It also is when that row is `not checked`, its cumulative
    chain outcome is `verified`, and none of its declared scope files changed
    between the commit the verification that last measured it `verified` read
    (``last_verified``) and ``measured_commit``: the card re-measurement rule
    closing reuse applies. This returns that second kind; a commit that is not
    named or cannot be read admits nothing.
    """
    by_commit: dict[str, list[tuple[str, str]]] = {}
    for card, outcome in sorted(rows.items()):
        verified_report, verified_commit = last_verified.get(card, ("", None))
        if (
            outcome == str(contract.CardOutcome.NOT_CHECKED)
            and cumulative.get(card) is contract.CardOutcome.VERIFIED
            and verified_commit is not None
        ):
            by_commit.setdefault(verified_commit, []).append((card, verified_report))
    if measured_commit is None or not by_commit:
        return ()
    from tools import round_evidence

    sections = round_evidence.card_sections(guide_text)
    section_cache: dict[str, Mapping[str, str]] = {}
    evidence: list[Any] = []
    for verified_commit, cards in sorted(by_commit.items()):
        try:
            changed = _changed_declared_scope(
                root,
                sections,
                [card for card, _ in cards],
                verified_commit,
                measured_commit,
                section_cache=section_cache,
            )
        except RoundCloseError:
            continue
        evidence.extend(
            contract.UnchangedScopeEvidence(
                card=card,
                verification_report=report,
                measured_commit=measured_commit,
                verified_report=verified_report,
                verified_commit=verified_commit,
            )
            for card, verified_report in cards
            if card not in changed
        )
    return tuple(evidence)


def closing_outcome_owner_errors(
    root: Path, text: str, payload: str, artifact_path: str
) -> list[str]:
    """Owner freshness of an editable closing outcome, by the replay's own rule.

    The replay refuses a closing outcome whose `no_history_run_id`,
    `execution_owner` or `verdict_owner` is blank or already used by its closing
    verification or by another closing outcome of that head, but only after the
    report is committed and immutable. This reads the same committed identities
    through `report_preflight.unfresh_launch_identities` while the draft can
    still change. Any other mode has no closing head and is not judged here; a
    head or admission that cannot be read is an error, never a pass.
    """
    root = root.resolve()
    try:
        if _unquoted(_package_field(text, "Mode")) != "closing":
            return []
        closing = _unquoted(_package_field(text, "Closing report"))
        if closing is None:
            return []
        head = canonical_ref(closing)
        _, verification = _committed_text(root, head)
        verifier, defects = report_preflight.admission_payload(verification)
        if verifier is None or defects:
            raise RoundCloseError(
                f"closing verification admission is missing; {next_step()}"
            )
        holders: dict[str, str] = {}
        for identity in report_preflight.launch_identities(verifier).values():
            holders.setdefault(identity, f"closing verification {head}")
        own = canonical_ref(artifact_path)
        for path, outcome in _committed_closing_outcomes(root, head).items():
            if canonical_ref(path) == own:
                continue
            measured, _ = report_preflight.admission_payload(outcome)
            for identity in report_preflight.launch_identities(measured or "").values():
                holders.setdefault(identity, f"closing outcome {path}")
    except RoundCloseError as error:
        return [f"closing outcome owner freshness cannot be checked: {error}"]
    identities = report_preflight.launch_identities(payload)
    return [
        f"outcome needs a fresh independent owner: {field} is blank"
        if field not in identities
        else f"outcome needs a fresh independent owner: {field} "
        f"{identities[field]!r} is already used by {holders[identities[field]]}"
        for field in report_preflight.unfresh_launch_identities(identities, holders)
    ]


def _decisions_by_identity(analysis: Any) -> dict[str, list[tuple[str, str]]]:
    """Every decision row the canonical reader accepted: identity -> (report, word).

    `analyze` has already stripped each row it refused (a planned-work conflict, an
    unresolved `landed` commit, a failed discharge), so `artifact.decisions` is the
    admitted set; the word is read from it first because the `landed` and
    `discharges` maps keep refused rows.
    """
    decided: dict[str, list[tuple[str, str]]] = {}
    for artifact in analysis.artifacts:
        if not artifact.active:
            continue
        for ref in artifact.decisions:
            word = (
                "landed"
                if ref in artifact.landed
                else "discharged"
                if ref in artifact.discharges
                else "rejected"
            )
            decided.setdefault(analysis.canonical_finding(ref), []).append(
                (artifact.path, word)
            )
    return decided


def _discharged_cards(analysis: Any) -> dict[str, list[tuple[str, str]]]:
    """Every residue card of an admitted `discharged` row: identity -> (report, card).

    The canonical reader admits a row naming the sole planning card recorded
    `partial`, or one `verified` card beside every planning card that ran and
    stopped short (`partial` or `failed`). Each cited card that is not `verified`
    is one the row closes; the verified card is closed by its own verification.
    """
    active = [artifact for artifact in analysis.artifacts if artifact.active]
    verified = {
        card
        for artifact in active
        for card, outcome in artifact.verifications.items()
        if outcome == "verified"
    }
    discharged: dict[str, list[tuple[str, str]]] = {}
    for artifact in active:
        for ref in artifact.decisions:
            for card in artifact.discharges.get(ref, ()):
                if card not in verified:
                    discharged.setdefault(analysis.canonical_finding(ref), []).append(
                        (artifact.path, card)
                    )
    return discharged


def _blob_at(root: Path, commit: str, identity: str) -> bytes | None:
    """One artifact's bytes at ``commit`` under either lifecycle root, else None.

    The exact spelling wins when both roots hold it; a spelling that is not a bare
    artifact identity is read only as written.
    """
    try:
        path = lifecycle_paths.committed_physical_path(root, commit, identity)
    except lifecycle_paths.AmbiguousArtifact as refusal:
        path = refusal.present[0]
    except (lifecycle_paths.AbsentArtifact, lifecycle_paths.GitReadFailed):
        return None
    if not identity.startswith(lifecycle_paths.ARTIFACT_ROOTS) and path != identity:
        return None  # not a bare artifact identity: read only as written
    try:
        return _committed_blob(root, commit, path, label="resume/decision-order")
    except RoundCloseError:
        return None


def _history(
    root: Path, head: str, path: PhysicalPath
) -> list[tuple[str, PhysicalPath]]:
    """``(commit, path at that commit)`` for every commit touching ``path``, oldest first.

    `--follow` walks forward only; with `--reverse` Git drops the history beyond
    a rename. `-M100%` follows an exact move (a lifecycle root migration) and
    never a near-copy such as a successor ledger, a merge lists what it brings
    in against its first parent, and paths stay unquoted.
    """

    def read() -> list[tuple[str, PhysicalPath]]:
        return lifecycle_paths.history(root, head, path)

    try:
        return (
            scoped_read(("history", str(root), head, path), read)
            if _full_shas(head)
            else read()
        )
    except lifecycle_paths.GitReadFailed as error:
        raise RoundCloseError(
            f"resume/decision-order: exit {error.returncode}: {error.detail}"
            f"; {next_step()}"
        ) from error


def _first_write(root: Path, head: str, path: str) -> list[tuple[str, str]]:
    """The history of ``path`` whose oldest entry is where it was first written.

    An exact move is followed; a move with an edit in the same commit is not,
    and its source's earlier history would be lost, so it refuses rather than
    anchoring later than the artifact's real first write.
    """
    try:
        typed_path = lifecycle_paths.committed_physical_path(root, head, path)
    except lifecycle_paths.AbsentArtifact:
        raise RoundCloseError(
            f"resume: {path} has no committed history; {next_step(NEXT_COMMIT)}"
        ) from None
    history = _history(root, head, typed_path)
    if not history:
        raise RoundCloseError(
            f"resume: {path} has no committed history; {next_step(NEXT_COMMIT)}"
        )
    commit, name = history[0]
    moved = [
        line.split("\t")[1]
        for line in _read_git(
            root,
            "resume/decision-order",
            "-c",
            "core.quotePath=false",
            "show",
            "--format=",
            "--name-status",
            "-M",
            "--diff-merges=first-parent",
            commit,
            objects=_full_shas(commit),
        ).splitlines()
        if line.startswith("R") and line.split("\t")[-1] == name
    ]
    if moved:
        raise RoundCloseError(
            f"resume: {name} was moved from {moved[0]} with an edit in {commit}; "
            "its first write cannot be read, so no decision closure is admitted"
            f"; {next_step()}"
        )
    return [(commit, str(name)) for commit, name in history]


def _adding_commit(root: Path, head: str, path: str) -> str:
    """The commit that first wrote ``path``, following exact moves."""
    staged = _PROSPECTIVE_GUIDE.get()
    if staged is not None and staged[0] == path:
        return head
    return _first_write(root, head, path)[0][0]


AFTER_HEAD = "after-head"


def _require_history_order(
    root: Path, earlier: str, later: str, *, where: str, strict: bool = False
) -> None:
    if earlier == AFTER_HEAD:
        raise RoundCloseError(
            f"resume: {where} contradicts committed history order; {next_step()}"
        )
    if later == AFTER_HEAD:
        return
    if (strict and earlier == later) or git(
        root, "resume/history-order", "merge-base", earlier, later
    ) != earlier:
        raise RoundCloseError(
            f"resume: {where} contradicts committed history order; {next_step()}"
        )


def _row_commit(root: Path, head: str, *, ledger: str, iteration: int) -> str:
    """The first commit whose ledger holds an O(``iteration``) row.

    The first write is what orders the row against a decision. A later edit of
    the row, even of its reading, never moves it later: a row rewritten to omit
    an IV after the decision is itself history rewritten. Any line opening
    `| n |` counts, so a version the register reader refuses cannot hide it.
    """
    row = re.compile(rf"^\|\s*{iteration}\s*\|", re.MULTILINE)
    for commit, path in _first_write(root, head, ledger):
        try:
            physical = lifecycle_paths.committed_physical_path(root, commit, path)
            blob = _committed_blob(
                root, commit, physical, label="resume/decision-order"
            )
        except (RoundCloseError, lifecycle_paths.AbsentArtifact):
            continue  # the commit removed the ledger
        if row.search(blob.decode("utf-8", "replace")):
            return commit
    raise RoundCloseError(
        f"resume: O({iteration}) has no committed first write in {ledger}"
        f"; {next_step()}"
    )


def _observation_inside_round(
    root: Path,
    head: str,
    *,
    ledger: str,
    iteration: int,
    phase: str,
    verification: str | None,
) -> bool:
    """Use a committed row's first write to place it against its verification."""
    if verification is None:
        return phase == "implement"
    try:
        row_commit = _row_commit(root, head, ledger=ledger, iteration=iteration)
    except RoundCloseError as error:
        if not str(error).startswith(
            f"resume: O({iteration}) has no committed first write in {ledger}; "
        ):
            raise
        return phase == "implement"
    if phase == "implement":
        return True
    verification_commit = _adding_commit(root, head, verification)
    return row_commit != verification_commit and _is_ancestor(
        root, row_commit, verification_commit
    )


def _require_committed_lifecycle_corpus(root: Path, *, boundary: str) -> None:
    """The guard's input corpus must retain exactly its committed lifecycle bytes."""
    guard = report_preflight._guard()
    # `-z` keeps every path verbatim; a rename's source follows as its own entry.
    # A directory entry (an ignored directory, an untracked nested repository)
    # can hold Markdown the reader parses, so it is refused like a file.
    uncommitted = [
        path
        for entry in run_step(
            "resume/decision-corpus",
            [
                "git",
                "-C",
                str(root),
                "status",
                "--porcelain",
                "-z",
                "--untracked-files=all",
                "--ignored=matching",
                "--",
                *guard.ARTIFACT_PATHSPECS,
            ],
        ).split("\0")
        if (path := entry[3:] if entry[2:3] == " " else entry).endswith((".md", "/"))
    ]
    # `git status` does not see an entry marked skip-worktree or assume-unchanged.
    uncommitted += [
        line[2:]
        for line in git(
            root,
            "resume/decision-corpus",
            "-c",
            "core.quotePath=false",
            "ls-files",
            "-v",
            "--",
            *guard.ARTIFACT_PATHSPECS,
        ).splitlines()
        if line[:1] == "S" or line[:1].islower()
    ]
    staged = _PROSPECTIVE_GUIDE.get()
    if staged is not None:
        uncommitted = [path for path in uncommitted if path != staged[0]]
    if uncommitted:
        raise RoundCloseError(
            f"{boundary} is read only from a lifecycle corpus identical to HEAD; "
            "uncommitted: "
            + ", ".join(sorted(uncommitted))
            + f"; {next_step(NEXT_COMMIT)}"
        )


def _decision_closures(
    contract: Any,
    root: Path,
    omitted: Iterable[str],
    decided: Mapping[str, list[tuple[str, str]]],
    analysis: Any,
    *,
    anchor: Callable[[str], str],
    where: str,
) -> tuple[Any, ...]:
    """Typed closures for held target refs a committed artifact omits.

    A held target ref may leave only through a decision row the canonical reader admits.
    It is read from a lifecycle corpus identical to HEAD, because an uncommitted
    report can widen what that reader admits, and from a decision report that
    already held its committed bytes at ``anchor(head)``: the commit that first
    wrote the omitting observation row, verification or replan guide. A later
    decision therefore never rewrites the history before it. An omitted ref no
    decision closes gets no closure, and the oracle refuses it.
    """
    candidates = [
        (ref, sorted(decided.get(analysis.canonical_finding(ref), ())))
        for ref in sorted(omitted)
    ]
    if not any(reports for _, reports in candidates):
        return ()
    _require_committed_lifecycle_corpus(root, boundary="resume: a decision closure")
    if (
        git(root, "resume/decision-corpus", "rev-parse", "--is-shallow-repository")
        == "true"
    ):
        raise RoundCloseError(
            "resume: a decision closure reads first writes from the whole history; "
            "this clone is shallow"
            f"; {next_step(NEXT_UNSHALLOW)}"
        )
    head = git(root, "resume/head", "rev-parse", "HEAD")
    written = anchor(head)
    closures = []
    for ref, reports in candidates:
        if not reports:
            continue
        closing = []
        for path, word in reports:
            committed = _blob_at(root, head, canonical_ref(path))
            if (
                committed is not None
                and _blob_at(root, written, canonical_ref(path)) == committed
            ):
                closing.append((path, word))
        if not closing:
            held_kind = "target IV" if "#IV-" in ref else "target ref"
            raise RoundCloseError(
                f"resume: {where} omits held {held_kind} {ref}, but its decision "
                f"({', '.join(path for path, _ in reports)}) was not committed by "
                f"{written}, the commit that first wrote it"
                f"; {next_step()}"
            )
        path, word = closing[0]
        closures.append(
            contract.TargetIVDecisionClosure(
                ref=ref,
                decision_report=canonical_ref(path),
                decision=word,
                omitting_commit=written,
            )
        )
    return tuple(closures)


def _closed_after_stop(
    contract: Any,
    root: Path,
    machine: Any,
    moved: frozenset[str],
    decided: Mapping[str, list[tuple[str, str]]],
    analysis: Any,
    *,
    reason: str,
    ledger: str,
    iteration: int,
) -> tuple[Any, ...]:
    """Held target refs a committed decision closed after the terminal stop.

    No observation may follow a stop, so the live open set may differ from the
    stopping O(n) only by held target refs leaving through a decision the
    canonical reader admits, first written after that O(n). Nothing is recorded:
    the stop stays the terminal truth. Any other difference closes nothing.
    A target-IV replan holds its Source IVs as target refs, not `open_target_ivs`.
    """
    held = frozenset(machine.open_target_ivs) | effect_pending_refs(machine)
    held |= {ref for ref in machine.pointers.target_open_refs if "#IV-" in ref}
    if not moved <= held:
        return ()
    closures = _decision_closures(
        contract,
        root,
        moved,
        decided,
        analysis,
        anchor=lambda head: head,
        where=f"the open set after the terminal {reason} stop",
    )
    if {closure.ref for closure in closures} != moved:
        return ()
    head = git(root, "resume/head", "rev-parse", "HEAD")
    stop = _row_commit(root, head, ledger=ledger, iteration=iteration)
    for closure in closures:
        added = _adding_commit(
            root,
            head,
            artifact_file(root, closure.decision_report).relative_to(root).as_posix(),
        )
        if added == stop or not _is_ancestor(root, stop, added):
            raise RoundCloseError(
                f"resume: the open set after the terminal {reason} stop omits held "
                f"target ref {closure.ref}, but its decision "
                f"({closure.decision_report}) was not first written after {stop}, "
                f"the commit that first wrote O({iteration}), which still holds it"
                f"; {next_step()}"
            )
    return closures


def _card_closures(
    contract: Any,
    root: Path,
    machine: Any,
    sources: Mapping[str, tuple[str, ...]],
    discharged: Mapping[str, list[tuple[str, str]]],
    decided: Mapping[str, list[tuple[str, str]]],
    analysis: Any,
    *,
    open_set: frozenset[str],
    anchor: Callable[[str], str],
) -> tuple[Any, ...]:
    """Typed closures for the dirty cards every Source of which a decision closed.

    A `discharged` row closes a Source on the residue cards it names; a `landed`
    or `rejected` row closes it outright, because the canonical reader admits
    one on planned work only once every planning card ran and stopped short.
    Read under the held-IV rule: from a lifecycle corpus identical to HEAD, and
    only from decision reports that already held their committed bytes at
    ``anchor(head)``, the commit that first wrote the observation. A Source this
    O(n) still lists, or a decision committed after the observation, closes
    nothing yet; a later observation may admit it.
    """
    candidates = {}
    for card in sorted(machine._dirty_target_cards()):
        refs = sources.get(card, ())
        reports = [
            [
                (path, "discharged")
                for path, cited in discharged.get(analysis.canonical_finding(ref), ())
                if canonical_ref(cited) == canonical_ref(card)
            ]
            + [
                (path, word)
                for path, word in decided.get(analysis.canonical_finding(ref), ())
                if word != "discharged"
            ]
            for ref in refs
        ]
        if refs and all(reports):
            candidates[card] = list(zip(refs, reports, strict=True))
    if not candidates:
        return ()
    _require_committed_lifecycle_corpus(
        root, boundary="resume: a discharged-card closure"
    )
    listed = {canonical_ref(ref) for ref in open_set}
    candidates = {
        card: pairs
        for card, pairs in candidates.items()
        if not any(canonical_ref(ref) in listed for ref, _ in pairs)
    }
    if not candidates:
        return ()
    if (
        git(root, "resume/decision-corpus", "rev-parse", "--is-shallow-repository")
        == "true"
    ):
        raise RoundCloseError(
            "resume: a discharged-card closure reads first writes from the whole "
            "history; this clone is shallow"
            f"; {next_step(NEXT_UNSHALLOW)}"
        )
    head = git(root, "resume/head", "rev-parse", "HEAD")
    written = anchor(head)
    closures = []
    for card, pairs in candidates.items():
        discharges, words = [], set()
        for ref, rows in pairs:
            committed = [
                (path, word)
                for path, word in rows
                if (blob := _blob_at(root, head, canonical_ref(path))) is not None
                and _blob_at(root, written, canonical_ref(path)) == blob
            ]
            if committed:
                discharges.append((canonical_ref(ref), canonical_ref(committed[0][0])))
                words.add(committed[0][1])
        if len(discharges) == len(pairs):
            closures.append(
                contract.DischargedCardClosure(
                    card=card,
                    discharges=tuple(discharges),
                    observation_commit=written,
                    decision="discharged" if "discharged" in words else min(words),
                )
            )
    return tuple(closures)


def _entering_accounting(
    contract: Any,
    root: Path,
    refs: frozenset[str],
    number: int,
    *,
    scoped_emitted: frozenset[str] = frozenset(),
    closing_emitted: frozenset[str] = frozenset(),
    effect_accounting: Mapping[str, Any] | None = None,
) -> tuple[Any, ...]:
    """New IV/EFF subjects and cycle-local cost come from immutable finding rows.

    An entering `EFF-nn` is admitted only when a replayed scoped or closing outcome
    report emitted it, with the accounting that report was replayed under.
    """
    guard = report_preflight._guard()
    result = []
    for ref in sorted(refs):
        path, _, identifier = ref.rpartition("#")
        _, text = _committed_text(root, path)
        matches = [
            cells
            for line in guard._finding_sections(report_preflight._visible(text))
            if (cells := guard._cells(line)) and cells[0] == identifier
        ]
        if len(matches) != 1 or not identifier.startswith("IV-"):
            if identifier.startswith("EFF-") and (
                ref in scoped_emitted or ref in closing_emitted
            ):
                kind = "scoped" if ref in scoped_emitted else "closing"
                if _unquoted(_package_field(text, "Mode")) != kind:
                    raise RoundCloseError(
                        f"resume: entering subject needs {kind} EFF evidence: {ref}"
                        f"; {next_step()}"
                    )
                entry = (effect_accounting or {}).get(ref)
                if entry is None or entry.current_cycle_cost != number:
                    raise RoundCloseError(
                        f"resume: entering subject needs {kind} EFF accounting: {ref}"
                        f"; {next_step(NEXT_RESUME_OUTCOME)}"
                    )
                effect_rows = [
                    cells
                    for line in guard._finding_sections(report_preflight._visible(text))
                    if (cells := guard._cells(line)) and cells[0] == identifier
                ]
                if (
                    len(effect_rows) != 1
                    or " | ".join(effect_rows[0][1:]) != entry.subject
                ):
                    raise RoundCloseError(
                        f"resume: {kind} EFF subject differs from accounting: {ref}"
                        f"; {next_step(NEXT_RESUME_OUTCOME)}"
                    )
                result.append(entry)
                continue
            raise RoundCloseError(
                f"resume: entering subject needs explicit IV finding evidence: {ref}"
                f"; {next_step()}"
            )
        # A fresh IV identity has no earlier cycle occurrence. Subject text is the
        # whole row, so unrelated findings never collapse to one invented label.
        result.append(
            contract.EnteringRefAccounting(
                ref=ref,
                subject=" | ".join(matches[0][1:]),
                prior_cycle_count=0,
                current_cycle_cost=number,
            )
        )
    return tuple(result)


IMPL_GUIDE_NAME = re.compile(r"-impl-guide-\d{8}-\d{4}\.md$")


IMPLEMENTATION_REPORT_PATTERNS = (
    "docs/impl-guides/*.md",
    "docs/plumbrule/impl-guides/*.md",
)
VERIFICATION_REPORT_PATTERNS = (
    "docs/impl-guides/*-verify-report-*.md",
    "docs/plumbrule/impl-guides/*-verify-report-*.md",
)
ROLE_GLOB = re.compile(r"\*-(impl-guide|impl-report|verify-report)-\*\.md")


def _is_implementation_report(path: str, text: str) -> bool:
    """Whether a committed path/text is an implementation report by the publication classifier (CR-01)."""
    has_token = _role(path) == "impl-report"
    if "## Card results" not in text and not has_token:
        return False
    guard = report_preflight._guard()
    try:
        role, _shape, _reason = guard._classify_lifecycle(path, text, committed=True)
        if role == guard.StagedRole.IMPLEMENTATION:
            return True
        return has_token and role == guard.StagedRole.UNKNOWN
    except ValueError:
        artifact, _shape = guard._artifact_from_text(path, text)
        if artifact.verifications or artifact.cards:
            return False
        return bool(artifact.results or has_token)


def _impl_report_stem(name: str) -> str | None:
    """The guide stem preceding a trailing `impl-report` role token, or None when tokenless."""
    matches = [
        match
        for match in LIFECYCLE_ROLE.finditer(name)
        if match.group(1) == "impl-report"
    ]
    return name[: matches[-1].start()] if matches else None


def _glob_role_admits(path: str, patterns: Sequence[str]) -> bool:
    """A `*-<role>-*.md` glob admits only a path whose last role token is its role.

    The glob alone is a substring test, and a target-IV replan guide's name
    ends in its source verification's stem: `*-verify-report-*.md` matches that
    guide and every implementation report of it too (v121 CR-01).
    """
    named = (ROLE_GLOB.fullmatch(pattern.rpartition("/")[2]) for pattern in patterns)
    roles = {match[1] for match in named if match is not None}
    return not roles or _role(path) in roles


OUTCOME_REPORT_PATTERNS = (
    "docs/audits/outcome-review*.md",
    "docs/plumbrule/audits/outcome-review*.md",
)
SUPERSEDES = re.compile(r"This report supersedes `([^`]+)`")
SUPERSEDED_HEADING = "## Superseded report"
LEGACY_IMPLEMENTATION_REPORT = re.compile(
    r"`?((?:docs/impl-guides|docs/plumbrule/impl-guides)/"
    r"[^\s`|,;()]+\.md)`?"
)
# The two cells a previous-head correction may change, masked for comparison.
_HEAD_SOURCE_LINE = re.compile(
    r"^(\*\*Source:\*\* `[^`\n]+`), `[^`\n]+`$", re.MULTILINE
)
_HEAD_FIELD_LINE = re.compile(
    r"^(- \*\*Previous verification-chain head:\*\*) .*$", re.MULTILINE
)


def _superseded_paragraphs(text: str) -> list[str]:
    section = report_preflight._section(
        report_preflight._visible(text), SUPERSEDED_HEADING
    )
    paragraphs: list[str] = []
    paragraph: list[str] = []
    for line in section:
        if not line.strip():
            if paragraph:
                paragraphs.append(" ".join(paragraph))
                paragraph = []
            continue
        paragraph.append(line.strip())
    if paragraph:
        paragraphs.append(" ".join(paragraph))
    return paragraphs


def superseded_report(text: str, *, strict: bool = False) -> str | None:
    """The earlier report of the same attempt this one explicitly replaces."""
    paragraphs = _superseded_paragraphs(text)
    matches = list(SUPERSEDES.finditer("\n".join(paragraphs)))
    if (
        strict
        and paragraphs
        and (
            re.match(r"This report supersedes `([^`]+)`[^\n]*?\.", paragraphs[0])
            is None
            or len(matches) != 1
        )
    ):
        raise RoundCloseError(
            "Superseded report section needs exactly one This report supersedes <path> "
            "sentence; it must end with "
            "`for the same delivery round and attempted card subset`"
            f"; {next_step()}"
        )
    return matches[0][1] if matches else None


def _legacy_superseded_report(
    text: str, committed_reports: Mapping[str, str] | None = None
) -> str | None:
    """Read one older implementation-report path from a legacy section."""
    paths = [
        match[1]
        for match in LEGACY_IMPLEMENTATION_REPORT.finditer(
            "\n".join(_superseded_paragraphs(text))
        )
    ]
    if committed_reports is not None:
        known = {canonical_ref(path) for path in committed_reports}
        paths = [path for path in paths if canonical_ref(path) in known]
    return paths[0] if len(paths) == 1 else None


def _report_path(reports: Mapping[str, str], path: str) -> str | None:
    identity = canonical_ref(path)
    return next(
        (candidate for candidate in reports if canonical_ref(candidate) == identity),
        None,
    )


def _committed_supersession(
    root: Path,
    path: str,
    text: str,
    committed_reports: Mapping[str, str],
) -> str | None:
    """Read a strict declaration, or one proven legacy declaration from HEAD."""
    try:
        return superseded_report(text, strict=True)
    except RoundCloseError as strict_error:
        # A malformed canonical claim remains malformed; only wording with no
        # canonical claim can use the committed-report compatibility rule.
        if superseded_report(text) is not None:
            raise
        current = _report_path(committed_reports, path)
        predecessor = _legacy_superseded_report(text, committed_reports)
        if current is None or committed_reports[current] != text or predecessor is None:
            raise strict_error
        old = _report_path(committed_reports, predecessor)
        if (
            old is None
            or not _stamp(old)
            or not _stamp(current)
            or _stamp(old) >= _stamp(current)
        ):
            raise RoundCloseError(
                f"progress/supersession: {current} names an unavailable or non-earlier report"
                f"; {next_step()}"
            ) from None
        try:
            _same_attempt(old, current, committed_reports, root=root)
        except RoundCloseError as error:
            raise RoundCloseError(
                f"progress/supersession: {current} does not supersede the same attempt {old}"
                f"; {next_step()}"
            ) from error
        return old


def committed_supersession(root: Path, path: str, text: str) -> str | None:
    """Read a committed implementation report's declared predecessor."""
    reports = _head_texts(
        root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
    )
    return _committed_supersession(root, path, text, reports)


def _scan_supersession(
    root: Path,
    path: str,
    text: str,
    committed_reports: Mapping[str, str],
) -> str | None:
    """Lenient repository scan: invalid claims are ignored, never raised."""
    current = _report_path(committed_reports, path)
    if current is not None and committed_reports[current] == text:
        try:
            return _committed_supersession(root, current, text, committed_reports)
        except RoundCloseError:
            return None
    try:
        return superseded_report(text, strict=True)
    except RoundCloseError:
        return None


def head_correction(old: str, new: str) -> bool:
    """`new` restates `old`, changing only its previous verification-chain head.

    Its standalone Source's second member and its Summary field may differ and
    it adds the `## Superseded report` section; every other byte is the same,
    so the attempt — guide, cards, result commit, round, evidence — is one.
    """

    def masked(text: str) -> str:
        lines = text.splitlines()
        if SUPERSEDED_HEADING in lines:
            start = lines.index(SUPERSEDED_HEADING)
            end = next(
                (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
                len(lines),
            )
            # The section declares the replacement and carries nothing else.
            body = [line for line in lines[start + 1 : end] if line.strip()]
            if len(body) != 1 or SUPERSEDES.search(body[0]) is None:
                return ""
            lines = lines[:start] + lines[end:]
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines).strip() + "\n")
        text, sources = _HEAD_SOURCE_LINE.subn(r"\1, `HEAD`", text)
        return _HEAD_FIELD_LINE.sub(r"\1 HEAD", text) if sources == 1 else ""

    before, after = masked(old), masked(new)
    return bool(before) and before == after and SUPERSEDED_HEADING not in old


def measurement_supplement_correction(old: str, new: str, *, old_path: str) -> bool:
    """Prove a same-attempt successor adds only its supplement and supersession."""
    if _visible_fields(old, "Measurement repair supplement"):
        return False
    visible = _visible_fields(new, "Measurement repair supplement")
    try:
        predecessor = superseded_report(new, strict=True)
    except RoundCloseError:
        return False
    if len(visible) != 1 or predecessor != old_path:
        return False
    line = re.compile(r"(?m)^- \*\*Measurement repair supplement:\*\* `([^`\n]+)`\r?\n")
    found = line.findall(new)
    if len(found) != 1 or found[0] != visible[0].strip("`"):
        return False
    without_section = new
    if old.endswith("\n"):
        section = (
            f"\n{SUPERSEDED_HEADING}\n\nThis report supersedes `{old_path}` "
            "for the same delivery round and attempted card subset.\n"
        )
    else:
        section = (
            f"\n\n{SUPERSEDED_HEADING}\n\nThis report supersedes `{old_path}` "
            "for the same delivery round and attempted card subset.\n"
        )
    if not without_section.endswith(section):
        return False
    without_section = without_section[: -len(section)]
    without_field, count = line.subn("", without_section)
    return count == 1 and without_field == old


def _head_texts(
    root: Path,
    patterns: Sequence[str],
    *,
    at: str = "HEAD",
    implementation_only: bool = False,
) -> dict[str, str]:
    """Every report matching ``patterns`` in one committed tree, HEAD by default.

    A path staged but not committed is not history: it is neither listed nor
    read, as an untracked one is not; an unborn branch has none. One
    `cat-file --batch` reads them all.
    """
    probe = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--verify", "-q", f"{at}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode == 1:
        return {}  # an unborn branch: nothing is committed yet
    if probe.returncode:
        raise RoundCloseError(
            f"preflight: {root} has no readable Git history; {next_step()}"
        )
    head = probe.stdout.strip()
    folders = sorted({pattern.rpartition("/")[0] for pattern in patterns})
    listed = _read_step(
        "resume/head-tree",
        [
            "git",
            "-C",
            str(root),
            "ls-tree",
            "-r",
            "-z",
            "--name-only",
            head,
            "--",
            *folders,
        ],
        strip=False,
        objects=_full_shas(head),
    )
    paths = sorted(
        path
        for path in listed.split("\0")
        if path
        and any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)
        and _glob_role_admits(path, patterns)
    )
    if not paths:
        return {}
    request = "".join(f"{head}:{path}\n" for path in paths).encode("utf-8")

    def read() -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            ["git", "-C", str(root), "cat-file", "--batch"],
            input=request,
            capture_output=True,
            check=False,
        )

    batch = (
        scoped_read(("batch", str(root), request), read, _succeeded)
        if _full_shas(head)
        else read()
    )
    if batch.returncode:
        raise RoundCloseError(
            f"resume/committed-report: reports are unavailable at {head}; {next_step()}"
        )
    texts: dict[str, str] = {}
    offset = 0
    for path in paths:
        header_end = batch.stdout.index(b"\n", offset)
        fields = batch.stdout[offset:header_end].split()
        if len(fields) != 3 or fields[1] != b"blob":
            raise RoundCloseError(
                f"resume/committed-report: {path} is unavailable at {head}"
                f"; {next_step()}"
            )
        size = int(fields[2])
        texts[path] = batch.stdout[header_end + 1 : header_end + 1 + size].decode(
            "utf-8"
        )
        offset = header_end + 1 + size + 1
    if implementation_only:
        texts = {
            path: text
            for path, text in texts.items()
            if _is_implementation_report(path, text)
        }
    return texts


def _attempt_report(
    root: Path, named: str, *, guide_id: str, previous: str | None
) -> tuple[str, str]:
    """The implementation report that stands for the attempt a verification names.

    The named report itself when its Source is `[guide, previous head]`. A
    committed successor may correct its previous head or add its measurement
    supplement, each under its exact byte comparison. No successor, several,
    a cycle, or one changing anything else still refuses. A same-attempt
    successor of a matching report that keeps its Source and adds no
    supplement is not followed here.
    """
    # A verification reusing the report its previous head verified re-measures
    # that attempt, whose Source names the head it was written against.
    walked: set[str] = set()
    while previous not in {None, "none"} and canonical_ref(str(previous)) not in walked:
        walked.add(canonical_ref(str(previous)))
        earlier = _committed_text(root, str(previous))[1]
        earlier_source = source_field(earlier)
        if len(earlier_source) != 3 or canonical_ref(
            earlier_source[1]
        ) != canonical_ref(named):
            break
        previous = _unquoted(_field(earlier, "Previous verification-chain head"))
    # The attempt the verification names: its guide, fed by its previous head.
    expected = attempt_identity.report_identity(
        (guide_id, canonical_ref(previous or "none")), None, ()
    )
    reports = _head_texts(
        root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
    )
    path, text = _committed_text(root, named)
    # Changed-result continuations need the new grant proof. Historical
    # same-result reports keep the established terminal-order validation.
    predecessor = _committed_supersession(root, path, text, reports)
    if predecessor is not None:
        _, predecessor_text = _committed_text(root, predecessor)
        if (
            _field(text, RESULT_COMMIT_LABEL)
            != _field(predecessor_text, RESULT_COMMIT_LABEL)
            or superseded_report(text) is None
        ):
            attempt_lineage(root, text, path)
    seen = {canonical_ref(path)}
    while True:
        corrects_head = bool(
            attempt_identity.compare(
                attempt_identity.report_identity(
                    [canonical_ref(entry) for entry in source_field(text)], None, ()
                ),
                expected,
            )
        )
        successors = [
            candidate
            for candidate, candidate_text in reports.items()
            if canonical_ref(
                _scan_supersession(root, candidate, candidate_text, reports) or ""
            )
            == canonical_ref(path)
        ]
        if not successors:
            if not corrects_head:
                break
            raise RoundCloseError(
                "resume: implementation guide or feedback differs from verification"
                f"; {next_step()}"
            )
        if len(successors) > 1:
            raise RoundCloseError(
                f"resume: {path} has more than one superseding report; {next_step()}"
            )
        successor = successors[0]
        if canonical_ref(successor) in seen:
            raise RoundCloseError(
                f"resume: cyclic implementation report supersession; {next_step()}"
            )
        candidate_text = reports[successor]
        stated, restated = (
            attempt_identity.report_identity(
                source_field(report),
                _visible_fields(report, "Measurement repair supplement"),
                (),
            )
            for report in (text, candidate_text)
        )
        differs = attempt_identity.compare(stated, restated)
        adds_supplement = "supplement" in differs and not stated.supplement
        keeps_source = not differs.keys() & {"guide", "feedback"}
        if not corrects_head and not adds_supplement and keeps_source:
            # An explicit same-attempt successor that keeps a right Source and
            # adds no supplement is not this reader's correction: the named
            # report stands, and supersession is judged where it always was.
            break
        valid = (
            head_correction(text, candidate_text)
            if corrects_head
            else measurement_supplement_correction(text, candidate_text, old_path=path)
        )
        if _stamp(successor) <= _stamp(path) or not valid:
            raise RoundCloseError(
                f"resume: {successor} changes more of {path} than its permitted "
                "same-attempt correction"
                f"; {next_step()}"
            )
        seen.add(canonical_ref(successor))
        path, text = successor, candidate_text
    return path, text


def _declared_successors(
    root: Path, old: str, *, besides: str | None = None
) -> list[str]:
    """Every report, committed or on disk, whose `## Superseded report` names ``old``.

    A successor written or staged and not yet committed counts: a second one
    must be refused before it can be committed beside it.
    """
    committed_reports = _head_texts(
        root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
    )
    texts = dict(committed_reports)
    for pattern in IMPLEMENTATION_REPORT_PATTERNS:
        for file in sorted(root.glob(pattern)):
            if file.is_file() and not file.is_symlink():
                rel = file.relative_to(root).as_posix()
                content = file.read_text(encoding="utf-8", errors="replace")
                if _is_implementation_report(rel, content):
                    texts[rel] = content
    skip = canonical_ref(besides) if besides else None
    return sorted(
        path
        for path, text in texts.items()
        if canonical_ref(path) != skip
        and canonical_ref(_scan_supersession(root, path, text, committed_reports) or "")
        == canonical_ref(old)
    )


def attempt_lineage(root: Path, text: str, report: str) -> list[str]:
    """The committed reports ``report`` replaces as the same attempt, nearest first.

    A report's own `## Superseded report` claim is read only once proven: the
    report it names is an earlier committed implementation report of the same
    attempt (`_same_attempt`) that no other report, committed or on disk,
    already replaces. Anything else refuses; each step back is earlier, so the
    walk ends.
    """
    reports = _head_texts(
        root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
    )
    current_report = _report_path(reports, report) or report
    declared = _committed_supersession(root, current_report, text, reports)
    if declared is None:
        return []
    by_identity = {canonical_ref(path): path for path in reports}
    lineage: list[str] = []
    current, current_text = current_report, text
    while declared is not None:
        old = by_identity.get(canonical_ref(declared))
        if old is None:
            raise RoundCloseError(
                f"supersession: {current} supersedes `{declared}`, which is no "
                "committed implementation report"
                f"; {next_step()}"
            )
        if _stamp(old) >= _stamp(current):
            raise RoundCloseError(
                f"progress/supersession: {current} names an unavailable or non-earlier report"
                f"; {next_step()}"
            )
        _same_attempt(
            old, current, {old: reports[old], current: current_text}, root=root
        )
        others = _declared_successors(root, old, besides=current)
        if others:
            raise RoundCloseError(
                f"supersession: {old} is already superseded by {others[0]}"
                f"; {next_step()}"
            )
        lineage.append(old)
        current, current_text = old, reports[old]
        declared = _committed_supersession(root, current, current_text, reports)
    return lineage


def committed_successor(root: Path, report: str) -> str | None:
    """The committed report that explicitly replaces ``report``, if one does."""
    reports = _head_texts(
        root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True
    )
    replacing = sorted(
        path
        for path, text in reports.items()
        if canonical_ref(_scan_supersession(root, path, text, reports) or "")
        == canonical_ref(report)
    )
    return replacing[0] if replacing else None


LIFECYCLE_MARKDOWN = ("docs/impl-guides/*.md", "docs/plumbrule/impl-guides/*.md")


def expected_previous_head(
    root: Path, *, guide: str, report: str, lineage: Sequence[str] = ()
) -> str | None:
    """The previous verification-chain head an implementation report must name.

    Its own guide's chain decides, never a replan source or any other execution
    feedback, read from HEAD as `progress` reads it: a verification is a report
    its content or name makes one, belonging to the first guide it links, with
    `_previous_head` and `_named_attempts`. A chain with more than one tip
    refuses. Otherwise the first verification of this attempt (the report or
    one it provably replaces, `attempt_lineage`) recorded it — a
    re-measurement's own previous head is that verification, never the
    attempt's. Before one does, the tip, provided the attempt is newer than it:
    `None` while the guide has no verification, a target-IV replan guide's
    first pass included. An attempt no verification names, older than the tip,
    is one the chain moved past and refuses. A path is returned as its
    repository names it.
    """
    guide_id = canonical_ref(guide)
    attempt = {canonical_ref(report), *(canonical_ref(path) for path in lineage)}
    texts = _head_texts(root, LIFECYCLE_MARKDOWN)
    physical = {canonical_ref(path): path for path in texts}
    guides = {
        identity
        for identity, path in physical.items()
        if CARD_HEADING.search(_unfenced(texts[path]))
    } | {guide_id}
    own: dict[LifecycleRef, LifecycleRef | None] = {}
    naming: dict[LifecycleRef, LifecycleRef | None] = {}
    reports: dict[str, str] = {}
    for identity, path in physical.items():
        text = texts[path]
        visible = _unfenced(text)
        if identity in guides or not (
            CARD_VERIFICATION.search(visible)
            or (not CARD_RESULTS.search(visible) and _role(path) == "verify-report")
        ):
            continue
        owner = next(
            (
                canonical_ref(link.partition("#")[0])
                for link in _report_guide_links(text)
                if canonical_ref(link.partition("#")[0]) in guides
            ),
            None,
        )
        if owner != guide_id:
            continue
        reports[path] = text
    retried = _retried_blocks(reports)
    for path, text in reports.items():
        identity = canonical_ref(path)
        if identity in retried:
            continue
        own[identity] = _previous_head(text)
        if _named_attempts(text) & attempt:
            naming[identity] = own[identity]
    tips = sorted(set(own) - {head for head in own.values() if head})
    if len(tips) > 1:
        raise RoundCloseError(
            f"preflight: {guide} has more than one verification-chain head: "
            + ", ".join(sorted(physical[tip] for tip in tips))
            + f"; {next_step()}"
        )
    if naming:
        # Each first verification of the attempt records the head that fed it;
        # they must state one attempt.
        first = {
            attempt_identity.report_identity(
                (guide_id, previous or "none"), None, ()
            ): previous
            for identity, previous in naming.items()
            if own[identity] not in naming
        }
        if len(first) != 1:
            raise RoundCloseError(
                f"preflight: verifications of {guide} name {report} with different previous heads"
                f"; {next_step()}"
            )
        previous = next(iter(first.values()))
        return physical.get(previous, previous) if previous else None
    if not tips:
        return None
    tip = physical[tips[0]]
    born = [stamp for stamp in (_stamp(path) for path in (report, *lineage)) if stamp]
    if born and _stamp(tip) and _stamp(tip) >= min(born):
        raise RoundCloseError(
            f"preflight: no verification names {report}, and its guide's chain head "
            f"{tip} is not older than it: the chain moved past this attempt"
            f"; {next_step()}"
        )
    return tip


def correct_head(*, root: Path, report: str, output: Path) -> dict[str, Any]:
    """Write the same-attempt successor that corrects only a previous head.

    ``report`` is a committed implementation report whose standalone Source and
    Summary name a wrong previous verification-chain head — a replan source
    written where its guide's own head belongs. The successor at ``output``
    (the same guide's report name, a later stamp) restates it byte for byte
    with that head corrected to `expected_previous_head` and a
    `## Superseded report` section; it is the same attempt, never new cost, and
    it changes no outcome. It is written, never staged or committed.
    """

    root = root.resolve()
    old, text = _committed_text(root, report)
    sources = source_field(text)
    if len(sources) != 2 or superseded_report(text, strict=True) is not None:
        # A verification's Source tuple has three members; its one correction
        # route is `correct-source` (pragmatic v159 CR-02).
        route = (
            NEXT_CORRECT_SOURCE.replace("<verification report>", old)
            if len(sources) == 3
            else None
        )
        raise RoundCloseError(
            "correct-head: needs one implementation report that supersedes none"
            f"; {next_step(route)}"
        )
    replacing = _declared_successors(root, old)
    if replacing:
        raise RoundCloseError(
            f"correct-head: {replacing[0]} already supersedes {old}"
            f"; {next_step(NEXT_RESUME)}"
        )
    new = output.resolve().relative_to(root).as_posix()
    old_stem = _impl_report_stem(Path(old).name)
    if (
        not _is_implementation_report(old, text)
        or not new.endswith(".md")
        or new == old
        or Path(new).parent != Path(old).parent
        or _role(new) in {"impl-guide", "verify-report"}
        or (old_stem is not None and _role(new) != "impl-report")
        or (bool(_stamp(old)) and (not _stamp(new) or _stamp(new) <= _stamp(old)))
        or (old_stem is not None and not Path(new).name.startswith(old_stem))
    ):
        raise RoundCloseError(
            "correct-head: the successor is the same guide's report with a later stamp"
            f"; {next_step(NEXT_CORRECT_HEAD)}"
        )
    head = expected_previous_head(root, guide=sources[0], report=old)
    if canonical_ref(head or "none") == canonical_ref(sources[1]):
        raise RoundCloseError(
            f"correct-head: {old} already names its previous head"
            f"; {next_step(NEXT_RESUME)}"
        )
    value = f"`{head}`" if head else "`none`"
    corrected, count = _HEAD_SOURCE_LINE.subn(rf"\1, {value}", text)
    corrected = _HEAD_FIELD_LINE.sub(rf"\1 {value}", corrected)
    corrected = (
        corrected.rstrip("\n")
        + f"\n\n{SUPERSEDED_HEADING}\n\nThis report supersedes `{old}` for the same "
        "delivery round and the same attempted card subset. It corrects only its "
        f"previous verification-chain head to {value}, its guide's own head; "
        "the execution feedback it records is unchanged.\n"
    )
    if count != 1 or not head_correction(text, corrected):
        raise RoundCloseError(
            f"correct-head: the report's Source line is not exact; {next_step()}"
        )
    # Every other byte is the committed report's, published through its own
    # preflight; the target's staged gate reads the successor on commit.
    errors = report_preflight.chain_head_errors(corrected, root=root, artifact_path=new)
    if errors:
        raise RoundCloseError(
            "correct-head/preflight: " + "; ".join(errors) + f"; {next_step()}"
        )
    _write_exclusive(root / new, corrected, step="correct-head")
    return {
        "schema": "round-close-head-correction-v1",
        "supersedes": old,
        "report": new,
        "previous_head": head,
        "committed": False,
    }


def correct_supplement(
    *, root: Path, report: str, supplement: str, output: Path
) -> dict[str, Any]:
    """Write a same-attempt successor adding only the repair supplement field."""

    root = root.resolve()
    old, text = _committed_text(root, report)
    source_fields = _visible_fields(text, "Source")
    source_refs = source_entries(source_fields[0]) if len(source_fields) == 1 else ()
    guide = source_refs[0] if len(source_refs) == 2 else ""
    if (
        not _is_implementation_report(old, text)
        or _role(guide) != "impl-guide"
        or Path(canonical_ref(old)).parent != Path(canonical_ref(guide)).parent
        or canonical_ref(_unquoted(_field(text, "Source guide")) or "")
        != canonical_ref(guide)
    ):
        raise RoundCloseError(
            f"correct-supplement: report belongs to another guide; {next_step()}"
        )
    if _visible_fields(text, "Measurement repair supplement"):
        raise RoundCloseError(
            "correct-supplement: report already names its measurement repair supplement"
            f"; {next_step(NEXT_RESUME)}"
        )
    try:
        if superseded_report(text, strict=True) is not None:
            raise RoundCloseError(
                "correct-supplement: report already supersedes another report"
                f"; {next_step()}"
            )
    except RoundCloseError as error:
        if str(error).startswith("correct-supplement:"):
            raise
        detail, route = step_route(str(error), None)
        raise RoundCloseError(
            f"correct-supplement: {detail}; {next_step(route)}"
        ) from error
    replacing = _declared_successors(root, old)
    if replacing:
        raise RoundCloseError(
            f"correct-supplement: {replacing[0]} already supersedes {old}"
            f"; {next_step(NEXT_RESUME)}"
        )
    new = output.resolve().relative_to(root).as_posix()
    old_stem = _impl_report_stem(Path(old).name)
    if (
        not new.endswith(".md")
        or new == old
        or Path(new).parent != Path(old).parent
        or _role(new) in {"impl-guide", "verify-report"}
        or (old_stem is not None and _role(new) != "impl-report")
        or (bool(_stamp(old)) and (not _stamp(new) or _stamp(new) <= _stamp(old)))
        or (old_stem is not None and not Path(new).name.startswith(old_stem))
    ):
        raise RoundCloseError(
            "correct-supplement: the successor is the same guide's report with a later stamp"
            f"; {next_step(NEXT_CORRECT_SUPPLEMENT)}"
        )
    if supplement != "none" and (
        not supplement.endswith(".md")
        or Path(supplement).is_absolute()
        or ".." in Path(supplement).parts
        or "`" in supplement
        or "\n" in supplement
        or "\r" in supplement
    ):
        raise RoundCloseError(
            "correct-supplement: supplement must be a repository-relative path or none"
            f"; {next_step(NEXT_CORRECT_SUPPLEMENT)}"
        )
    summary_indices = [
        index
        for index, line in enumerate(report_preflight._visible(text))
        if line.strip() == "## Summary"
    ]
    raw_lines = text.splitlines(keepends=True)
    if len(summary_indices) != 1 or summary_indices[0] >= len(raw_lines):
        raise RoundCloseError(
            "correct-supplement: report needs one visible Summary section"
            f"; {next_step()}"
        )
    insertion = sum(len(line) for line in raw_lines[: summary_indices[0] + 1])
    newline = "\r\n" if raw_lines[summary_indices[0]].endswith("\r\n") else "\n"
    field = f"- **Measurement repair supplement:** `{supplement}`{newline}"
    corrected = text[:insertion] + field + text[insertion:]
    separator = "\n" if corrected.endswith("\n") else "\n\n"
    corrected += (
        separator
        + f"{SUPERSEDED_HEADING}\n\nThis report supersedes `{old}` for the same "
        "delivery round and attempted card subset.\n"
    )
    if not measurement_supplement_correction(text, corrected, old_path=old):
        raise RoundCloseError(
            "correct-supplement: report is not an exact supplement correction"
            f"; {next_step()}"
        )
    _write_exclusive(root / new, corrected, step="correct-supplement")
    return {
        "schema": "round-close-supplement-correction-v1",
        "supersedes": old,
        "report": new,
        "supplement": supplement,
        "committed": False,
    }


def correct_source(*, root: Path, report: str, output: Path) -> dict[str, Any]:
    """Write the same-attempt successor correcting only a verification's `Source reports`.

    ``report`` is a committed verification report whose `Source reports` resume
    refuses (`source_reports_refusal`). The successor at ``output`` — the same
    guide's verification name with a later stamp — restates it byte for byte with
    that one line set to the value `accepted_source_reports` names first, plus a
    `## Superseded report` section (the guard's `restate_source_reports`). The
    original stays the attempt's verification for resume, observe, progress and
    the terminal — its cards, verdicts, admission, round, cost and findings —
    and resume reads its `Source reports` from the correction. It is written,
    never staged or committed (pragmatic v159 CR-02).
    """

    root = root.resolve()
    old, text = _committed_text(root, report)
    sources = source_field(text)
    if (
        _role(old) != "verify-report"
        or not CARD_VERIFICATION.search(_unfenced(text))
        or len(sources) != 3
        or superseded_report(text) is not None
    ):
        raise RoundCloseError(
            "correct-source: needs one committed verification report that supersedes none"
            f"; {next_step()}"
        )
    accepted = accepted_source_reports(root, sources[0])
    if source_reports_refusal(text, accepted) is None:
        raise RoundCloseError(
            f"correct-source: resume already accepts the Source reports of {old}"
            f"; {next_step(NEXT_RESUME)}"
        )
    candidates = dict(_head_texts(root, VERIFICATION_REPORT_PATTERNS))
    for pattern in VERIFICATION_REPORT_PATTERNS:
        for file in sorted(root.glob(pattern)):
            if file.is_file() and not file.is_symlink():
                candidates[file.relative_to(root).as_posix()] = file.read_text(
                    encoding="utf-8", errors="replace"
                )
    replacing = sorted(
        path
        for path, candidate in candidates.items()
        if canonical_ref(path) != canonical_ref(old)
        and canonical_ref(superseded_report(candidate) or "") == canonical_ref(old)
    )
    if replacing:
        raise RoundCloseError(
            f"correct-source: {replacing[0]} already supersedes {old}"
            f"; {next_step(NEXT_RESUME)}"
        )
    new = output.resolve().relative_to(root).as_posix()
    stem = Path(old).name.rpartition("-verify-report-")[0]
    if (
        Path(new).parent != Path(old).parent
        or _role(new) != "verify-report"
        or _stamp(new) <= _stamp(old)
        or Path(new).name.rpartition("-verify-report-")[0] != stem
    ):
        raise RoundCloseError(
            "correct-source: the successor is the same guide's verification report "
            "with a later stamp"
            f"; {next_step(NEXT_CORRECT_SOURCE)}"
        )
    guard = report_preflight._guard()
    corrected = guard.restate_source_reports(
        text, old, ", ".join(f"`{path}`" for path in accepted[0])
    )
    if (
        corrected is None
        or not guard.source_reports_restatement(text, corrected, old)
        or source_reports_refusal(corrected, accepted) is not None
    ):
        raise RoundCloseError(
            "correct-source: the report's Source reports line is not exact"
            f"; {next_step()}"
        )
    _write_exclusive(root / new, corrected, step="correct-source")
    return {
        "schema": "round-close-source-correction-v1",
        "supersedes": old,
        "report": new,
        "source_reports": list(accepted[0]),
        "committed": False,
    }


@dataclass(frozen=True)
class _GuideSegment:
    """One guide of a Goal package's delivery and the attempts it completed."""

    physical: str
    guide_id: str
    text: str
    links: tuple[tuple[str, str, str, str, int], ...]
    source_head: str | None
    source_head_physical: str | None
    source_outcome: str | None = None


def attempt_rounds(implementations: Sequence[str], *, first: int) -> list[int]:
    """Each chain link's delivery round, by attempt order alone.

    A delivery round is one implementation attempt and its fresh verification
    (`review-cycle/SKILL.md` "Delivery-round identity"). A link whose
    implementation report differs from its predecessor's opens the next round;
    one reusing it is a re-measurement and keeps the round. A report's own
    `**Delivery round:**` ordinal is an author's label and is never read here:
    a repair report that copied its predecessor's label must not cost the
    cycle its ledger (pragmatic v155 CR-01).
    """
    return attempt_identity.delivery_rounds(implementations, first=first)


def source_report_tuples(
    roots: tuple[str, ...], own: tuple[str, ...] = ()
) -> tuple[tuple[str, ...], ...]:
    """The `Source reports` values one guide's reports may declare, the one to write first.

    An EFF or target-IV replan guide's reports write that guide's own Source
    (``own``); the Goal's roots stay accepted there too (2026-10-07 OP-01, v94
    CR-01). Every other guide's reports write the Goal's roots. Resume, draft
    preflight, the staged gate and the verifier payload read this one set
    (pragmatic v159 CR-01).
    """
    return (own, roots) if own else (roots,)


def accepted_source_reports(root: Path, guide: str) -> tuple[tuple[str, ...], ...]:
    """`source_report_tuples` for ``guide`` as `resume` derives it, physical paths at HEAD.

    Empty for a guide outside a Goal package, whose reports resume never reads.
    """
    root = root.resolve()
    physical, text = _committed_text(root, guide)
    if _package_field(text, "Goal doc") is None:
        return ()
    package = _resume_package_tuple(text)
    goal_text = _committed_text(root, package["Goal doc"])[1]
    roots = tuple(
        _committed_text(root, path)[0]
        for path in source_field(goal_text, "Source reports")
    )
    predecessor = _replan_predecessor(root, canonical_ref(physical), text, package)
    own = () if predecessor is None else (predecessor[3] or predecessor[1],)
    return source_report_tuples(roots, own)


def source_reports_refusal(
    text: str, accepted: Sequence[tuple[str, ...]]
) -> str | None:
    """Resume's refusal of the `Source reports` ``text`` declares; None when accepted or absent."""
    declared = _logical_field(text, "Source reports")
    if declared is None or not accepted:
        return None
    value = tuple(canonical_ref(ref) for ref in source_entries(declared))
    if value in {tuple(canonical_ref(ref) for ref in item) for item in accepted}:
        return None
    return "resume: report Source reports differ from Goal roots"


def _guide_links(
    root: Path,
    *,
    guide_id: str,
    head: str,
    package: Mapping[str, str],
    roots: tuple[str, ...],
    bound: int,
    effect_source: tuple[str, ...] = (),
) -> list[tuple[str, str, str, str, int]]:
    """Walk one guide's committed verification chain back from ``head``.

    Each report's ``Source reports`` is judged by `source_reports_refusal` against
    `source_report_tuples` of the Goal's roots and, for an EFF replan or target-IV
    replan guide, that guide's own Source (``effect_source``).
    """
    accepted = source_report_tuples(roots, effect_source)
    chain: list[tuple[str, str, str, str, int]] = []
    seen: set[str] = set()
    current: str | None = head
    while current is not None:
        current, verify_text = _committed_text(root, current)
        identity = canonical_ref(current)
        if identity in seen:
            raise RoundCloseError(f"resume: cyclic verification chain; {next_step()}")
        seen.add(identity)
        source = source_field(verify_text)
        previous = _unquoted(_field(verify_text, "Previous verification-chain head"))
        # The attempt this link verifies, as its Source names it and as resume reads it.
        differs = (
            attempt_identity.compare(
                attempt_identity.report_identity(
                    (canonical_ref(source[0]), canonical_ref(source[2])), None, ()
                ),
                attempt_identity.report_identity(
                    (guide_id, canonical_ref(previous or "none")), None, ()
                ),
            )
            if len(source) == 3
            else {"guide": (None, guide_id)}
        )
        if "guide" in differs:
            raise RoundCloseError(
                "resume: verification must name the exact current guide, implementation and previous head"
                f"; {next_step(NEXT_RESUME)}"
            )
        if _resume_package_tuple(verify_text) != package:
            raise RoundCloseError(
                f"resume: verification belongs to another Goal package; {next_step()}"
            )
        corrected = superseded_report(verify_text)
        if (
            corrected is not None
            and _source_correction(root, corrected, _committed_text(root, corrected)[1])
            == verify_text
        ):
            raise RoundCloseError(
                f"resume: {current} corrects the Source reports of {corrected}; "
                f"resume from {corrected}"
                f"; {next_step(NEXT_RESUME.replace('<verification report>', corrected))}"
            )
        if "feedback" in differs:
            raise RoundCloseError(
                "resume: previous verification head differs from Source tuple"
                f"; {next_step()}"
            )
        impl_path, impl_text = _attempt_report(
            root, source[1], guide_id=guide_id, previous=previous
        )
        if _resume_package_tuple(impl_text) != package:
            raise RoundCloseError(
                f"resume: implementation belongs to another Goal package; {next_step()}"
            )
        for report_text, report_path in (
            (impl_text, impl_path),
            (verify_text, current),
        ):
            refusal = source_reports_refusal(report_text, accepted)
            if refusal is not None and report_path == current:
                # The one field `correct-source` corrects is read from its correction.
                refusal = source_reports_refusal(
                    _source_correction(root, current, verify_text), accepted
                )
            if refusal is not None:
                # A verification's `Source reports` has its one correction route;
                # an implementation report's has none (pragmatic v159 CR-02).
                route = (
                    NEXT_CORRECT_SOURCE.replace("<verification report>", current)
                    if report_path == current
                    else None
                )
                raise RoundCloseError(f"{refusal}; {next_step(route)}")
        round_match = DELIVERY_ROUND_FIELD.search(verify_text)
        if round_match is None or int(round_match[2]) > bound:
            raise RoundCloseError(
                "resume: verification needs a Delivery round within its recorded bound and the current package bound"
                f"; {next_step()}"
            )
        payload, defects = report_preflight.admission_payload(verify_text)
        if payload is None:
            defects.append("missing protected independent admission")
        else:
            admitted = re.match(
                r"`?([0-9a-f]{40})(?:`|\s|$)", _field(verify_text, "Commit") or ""
            )
            # A chain link is committed history: its persisted admission is read
            # in the committed-report context, never re-admitted as fresh.
            defects.extend(
                validate_record_bytes(
                    payload,
                    admitted_head=admitted[1] if admitted else None,
                    root=root,
                    committed=CommittedReport(
                        path=current, data=verify_text.encode("utf-8")
                    ),
                )
            )
        if defects:
            raise RoundCloseError("resume: " + "; ".join(defects) + f"; {next_step()}")
        # The link's round is its attempt's position (`attempt_rounds`, read by
        # `resume_machine`); the recorded bound stands in until then.
        chain.append((current, verify_text, impl_path, impl_text, int(round_match[2])))
        current = previous
    chain.reverse()
    return chain


def _refuse_verification_successor(root: Path, head: str) -> None:
    requested_head = canonical_ref(head)
    for candidate in _tracked(root, *VERIFICATION_REPORT_PATTERNS):
        candidate_text = lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, candidate)
        )
        if (
            canonical_ref(
                _unquoted(_field(candidate_text, "Previous verification-chain head"))
                or ""
            )
            == requested_head
        ):
            raise RoundCloseError(
                f"resume: supplied verification has a committed successor: {candidate}"
                f"; {next_step(NEXT_RESUME.replace('<verification report>', candidate))}"
            )


def _replan_predecessor(
    root: Path, guide_id: str, guide_text: str, package: Mapping[str, str]
) -> tuple[str, str, str, str | None] | None:
    """Read an IV source head or an EFF outcome's closing head from content."""
    if guide_id == package["First guide"]:
        return None
    header = CARD_HEADING.split(
        "\n".join(report_preflight._visible(guide_text)), maxsplit=1
    )[0]
    sources = source_entries(_package_field(header, "Source"))
    if len(sources) != 1:
        return None
    head_physical, head_text = _committed_text(root, sources[0])
    visible = "\n".join(report_preflight._visible(head_text))
    source_outcome = None
    if _unquoted(_package_field(head_text, "Mode")) == "closing":
        if CARD_VERIFICATION.search(visible) or CARD_RESULTS.search(visible):
            raise RoundCloseError(
                f"resume: replan source has conflicting artifact roles; {next_step()}"
            )
        source_outcome = head_physical
        closing = _unquoted(_package_field(head_text, "Closing report"))
        if (
            closing is None
            or _unquoted(_package_field(head_text, "Source report")) is None
        ):
            raise RoundCloseError(
                "resume: effect source needs exact source and closing reports"
                f"; {next_step()}"
            )
        head_physical, head_text = _committed_text(root, closing)
        visible = "\n".join(report_preflight._visible(head_text))
    elif not CARD_VERIFICATION.search(visible):
        return None
    if not CARD_VERIFICATION.search(visible) or CARD_RESULTS.search(visible):
        raise RoundCloseError(
            f"resume: replan closing head is not a verification report; {next_step()}"
        )
    head_source = source_entries(_package_field(head_text, "Source"))
    if len(head_source) != 3:
        raise RoundCloseError(
            f"resume: replan source {head_physical} names no exact guide, implementation and previous head"
            f"; {next_step()}"
        )
    predecessor = canonical_ref(head_source[0])
    if predecessor == guide_id:
        raise RoundCloseError(
            f"resume: replanned guide {guide_id} names its own head; {next_step()}"
        )
    if _resume_package_tuple(head_text) != package:
        raise RoundCloseError(
            f"resume: replan source {head_physical} belongs to another Goal package"
            f"; {next_step()}"
        )
    return canonical_ref(head_physical), head_physical, predecessor, source_outcome


def prospective_replan_errors(
    root: Path, guide: str, *, ledger: Path | None = None
) -> list[str]:
    """Return resume's admission refusal for a staged target-IV replan, if any."""
    from tools import inner_redispatch

    root = root.resolve()
    token: contextvars.Token[tuple[str, str] | None] | None = None
    try:
        physical = artifact_file(root, guide).relative_to(root).as_posix()
        text = _committed_blob(
            root,
            "",
            lifecycle_paths.physical_path(root, physical),
            label="staged replan",
        ).decode("utf-8")
        if _package_field(text, "Goal doc") is None:
            return []
        token = _PROSPECTIVE_GUIDE.set((physical, text))
        package = _resume_package_tuple(text)
        predecessor = _replan_predecessor(root, canonical_ref(physical), text, package)
        if predecessor is None or predecessor[3] is not None:
            return []
        if ledger is None:
            parent = package["Parent cycle"]
            if parent.casefold() in inner_redispatch.STANDALONE_PARENTS:
                return []
            ledgers = inner_redispatch.cycle_ledgers(root, parent)
            if len(ledgers) != 1:
                return []
            ledger = root / ledgers[0]
        resume_machine(
            root=root,
            guide=physical,
            verification=predecessor[1],
            ledger=ledger,
            _replay_committed_scoped=True,
        )
    except RoundCloseError as error:
        return [str(error)]
    finally:
        if token is not None:
            _PROSPECTIVE_GUIDE.reset(token)
    return []


def _refuse_replan_forks(
    root: Path,
    *,
    head: str,
    predecessor: str,
    successor: str,
    source_outcome: str | None = None,
) -> None:
    """A replan source head ends its guide and starts exactly one successor guide."""
    _refuse_verification_successor(root, head)
    for candidate in _tracked(
        root,
        "docs/impl-guides/*.md",
        "docs/plumbrule/impl-guides/*.md",
    ):
        text = lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, candidate)
        )
        source = canonical_ref(source_outcome or head)
        if (
            source.rpartition("/")[2] not in text
            and head.rpartition("/")[2] not in text
        ):
            continue
        visible = "\n".join(report_preflight._visible(text))
        sources = [canonical_ref(ref) for ref in source_field(visible)]
        if CARD_RESULTS.search(visible) and sources == [predecessor, head]:
            raise RoundCloseError(
                f"resume: replan source {head} has a later attempt on its own guide: {candidate}"
                f"; {next_step()}"
            )
        if (
            CARD_HEADING.search(visible)
            and sources == [source]
            and canonical_ref(candidate) != successor
        ):
            raise RoundCloseError(
                f"resume: replan source {head} starts more than one guide: {candidate}"
                f"; {next_step()}"
            )


def _refuse_successor_guide(
    root: Path, head: str, *, ledger_text: str | None = None
) -> None:
    """A head that already starts a committed replan guide is resumed from that guide."""
    head_id = canonical_ref(head)
    for candidate in _tracked(
        root, "docs/impl-guides/*.md", "docs/plumbrule/impl-guides/*.md"
    ):
        text = lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, candidate)
        )
        visible = "\n".join(report_preflight._visible(text))
        if not CARD_HEADING.search(visible):
            continue
        if head_id.rpartition("/")[2] not in text:
            continue
        sources = [canonical_ref(ref) for ref in source_field(visible)]
        if sources == [head_id]:
            if ledger_text is not None and candidate not in ledger_text:
                continue
            raise RoundCloseError(
                f"resume: {head} already starts the replan guide {candidate}; "
                "resume from that guide"
                f"; {next_step(NEXT_RESUME.replace('<guide>', candidate))}"
            )


def _guide_segments(
    root: Path,
    *,
    guide: str,
    verification: str,
    pending_attempt: attempt_identity.AttemptIdentity | None,
    package: Mapping[str, str],
    roots: tuple[str, ...],
    bound: int,
) -> list[_GuideSegment]:
    """Follow committed target-IV replans back to the chain's root guide."""
    segments: list[_GuideSegment] = []
    seen: set[str] = set()
    physical, text = _committed_text(root, guide)
    head: str | None = verification
    while True:
        guide_id = canonical_ref(physical)
        if guide_id in seen:
            raise RoundCloseError(f"resume: cyclic guide chain; {next_step()}")
        seen.add(guide_id)
        if _resume_package_tuple(text) != package:
            raise RoundCloseError(
                f"resume: guide {physical} belongs to another Goal package"
                f"; {next_step()}"
            )
        predecessor = _replan_predecessor(root, guide_id, text, package)
        links: list[tuple[str, str, str, str, int]] = []
        if head is not None:
            head_physical, head_text = _committed_text(root, head)
            head_source = source_field(head_text)
            if (
                not segments
                and predecessor is not None
                and canonical_ref(head_physical) == predecessor[0]
            ):
                # Admission only: the requested guide has no completed attempt yet.
                admits_pending_effect_attempt = (
                    pending_attempt is not None
                    and pending_attempt.guide == guide_id
                    and predecessor[3] is not None
                )
                for candidate in _tracked(
                    root,
                    *IMPLEMENTATION_REPORT_PATTERNS,
                ):
                    candidate_text = lifecycle_paths.read_artifact(
                        root, lifecycle_paths.physical_path(root, candidate)
                    )
                    if not _is_implementation_report(candidate, candidate_text):
                        continue
                    sources = source_field(candidate_text)
                    if (
                        sources
                        and canonical_ref(sources[0]) == guide_id
                        and not admits_pending_effect_attempt
                    ):
                        raise RoundCloseError(
                            f"resume: the replanned guide's first attempt {candidate} is "
                            "committed; resume from its verification once that is committed"
                            f"; {next_step(NEXT_IMPL_VERIFY)}"
                        )
            elif head_source and canonical_ref(head_source[0]) == guide_id:
                links = _guide_links(
                    root,
                    guide_id=guide_id,
                    head=head,
                    package=package,
                    roots=roots,
                    bound=bound,
                    effect_source=(
                        ()
                        if predecessor is None
                        else (canonical_ref(predecessor[3] or predecessor[0]),)
                    ),
                )
            else:
                raise RoundCloseError(
                    "resume: verification must name the exact current guide, implementation and previous head"
                    f"; {next_step()}"
                )
        if predecessor is not None and predecessor[3] is not None:
            _refuse_effect_report_forks(
                root,
                guide_id=guide_id,
                links=links,
                pending_attempt=(
                    pending_attempt
                    if pending_attempt is not None and pending_attempt.guide == guide_id
                    else None
                ),
            )
        segments.append(
            _GuideSegment(
                physical=physical,
                guide_id=guide_id,
                text=text,
                links=tuple(links),
                source_head=None if predecessor is None else predecessor[0],
                source_head_physical=None if predecessor is None else predecessor[1],
                source_outcome=None if predecessor is None else predecessor[3],
            )
        )
        if predecessor is None:
            break
        _refuse_replan_forks(
            root,
            head=predecessor[0],
            predecessor=predecessor[2],
            successor=guide_id,
            source_outcome=predecessor[3],
        )
        head = predecessor[1]
        physical, text = _committed_text(root, predecessor[2])
    segments.reverse()
    return segments


def _refuse_effect_report_forks(
    root: Path,
    *,
    guide_id: str,
    links: Sequence[tuple[str, str, str, str, int]],
    pending_attempt: attempt_identity.AttemptIdentity | None,
) -> None:
    """Every committed EFF-guide report must belong to its reconstructed chain.

    An explicit, proven same-attempt supersession changes the report, not cost.
    A parallel verification or an additional unsuperseded attempt is history the
    selected head cannot omit, regardless of either report's file name.
    """
    texts = _head_texts(root, LIFECYCLE_MARKDOWN)
    implementations: list[str] = []
    implementation_identities: dict[str, attempt_identity.AttemptIdentity] = {}
    verifications: set[str] = set()
    for path, text in texts.items():
        visible = "\n".join(report_preflight._visible(text))
        is_implementation = CARD_RESULTS.search(visible) is not None
        is_verification = CARD_VERIFICATION.search(visible) is not None
        if not (is_implementation or is_verification):
            continue
        sources = [
            source_entries(value) for value in report_preflight.standalone_sources(text)
        ]
        own_source = any(
            source and canonical_ref(source[0]) == guide_id for source in sources
        )
        own_card = any(
            canonical_ref(ref.rpartition("#")[0]) == guide_id
            for ref in CARD_REF_ROW.findall(visible)
        )
        if not (own_source or own_card):
            continue
        if (
            is_implementation == is_verification
            or len(sources) != 1
            or not sources[0]
            or canonical_ref(sources[0][0]) != guide_id
        ):
            raise RoundCloseError(
                f"resume: effect report has ambiguous role or guide: {path}"
                f"; {next_step()}"
            )
        if is_implementation:
            implementations.append(path)
            implementation_identities[canonical_ref(path)] = (
                attempt_identity.report_identity(
                    tuple(canonical_ref(ref) for ref in sources[0]),
                    _visible_fields(text, "Measurement repair supplement"),
                    (canonical_ref(ref) for ref in CARD_REF_ROW.findall(visible)),
                )
            )
        else:
            verifications.add(canonical_ref(path))
    # A proven `Source reports` correction is its original's, never a parallel report.
    verifications -= _source_corrections(
        {
            path: text
            for path, text in texts.items()
            if canonical_ref(path) in verifications
        }
    )
    expected_verifications = {canonical_ref(link[0]) for link in links}
    if verifications != expected_verifications:
        raise RoundCloseError(
            "resume: effect verification chain omits a committed report: "
            + ", ".join(sorted(verifications - expected_verifications))
            + f"; {next_step()}"
        )
    successors = _attempt_successors(implementations, texts, root=root)
    effective = {
        canonical_ref(path) for path in implementations if path not in successors
    }
    selected: set[str] = set()
    for _, _, implementation, _, _ in links:
        while implementation in successors:
            implementation = successors[implementation]
        selected.add(canonical_ref(implementation))
    if pending_attempt is not None:
        raw_feedback = pending_attempt.feedback
        feedback = (
            ("none",)
            if not links
            else tuple(
                str(item)
                for item in (
                    raw_feedback if isinstance(raw_feedback, tuple) else (raw_feedback,)
                )
            )
        )
        expected = attempt_identity.report_identity(
            (guide_id, *feedback),
            (
                []
                if pending_attempt.supplement is None
                else [f"`{pending_attempt.supplement}`"]
            ),
            pending_attempt.cards,
        )
        matching = [
            path
            for path in effective
            if not attempt_identity.compare(implementation_identities[path], expected)
        ]
        if len(matching) == 1:
            selected.add(canonical_ref(matching[0]))
        elif not matching:
            card_mismatches = [
                path
                for path in effective
                if implementation_identities[path].guide == expected.guide
                and implementation_identities[path].feedback == expected.feedback
                and implementation_identities[path].supplement == expected.supplement
                and implementation_identities[path].cards != expected.cards
            ]
            if card_mismatches:
                path = sorted(card_mismatches)[0]
                committed_cards = sorted(implementation_identities[path].cards)
                context_cards = sorted(expected.cards)
                raise RoundCloseError(
                    "resume: effect chain omits an unsuperseded implementation report: "
                    f"{path}; committed attempt cards {committed_cards} differ from "
                    f"context cards {context_cards}; {next_step()}"
                )
    if effective != selected:
        raise RoundCloseError(
            "resume: effect chain omits an unsuperseded implementation report: "
            + ", ".join(sorted(effective - selected))
            + f"; {next_step()}"
        )


def _target_iv_replan(
    contract: Any, guard: Any, root: Path, segment: _GuideSegment
) -> tuple[Any, frozenset[str]]:
    """Derive the replan evidence exactly from the committed guide and its source head."""
    assert segment.source_head is not None and segment.source_head_physical
    artifact, _ = guard._artifact_from_text(segment.physical, segment.text)
    if artifact.errors:
        raise RoundCloseError(
            "resume: " + "; ".join(artifact.errors) + f"; {next_step()}"
        )
    _, head_text = _committed_text(root, segment.source_head_physical)
    head, _ = guard._artifact_from_text(segment.source_head_physical, head_text)
    if head.errors:
        raise RoundCloseError("resume: " + "; ".join(head.errors) + f"; {next_step()}")
    card_sources = {card.key: frozenset(card.sources) for card in artifact.cards}
    historical = sorted(
        {
            ref
            for sources in card_sources.values()
            for ref in sources
            if ref.rpartition("#")[2].startswith("IV-")
            and "-verify-report-" not in ref.rpartition("#")[0]
        }
    )
    evidence = contract.TargetIVReplanEvidence(
        guide=segment.guide_id,
        source_reports=frozenset({segment.source_head}),
        card_sources=card_sources,
        carried_target_ivs=frozenset(head.carried_ivs),
        historical_target_ivs=tuple(
            _historical_target_iv(contract, guard, root, ref) for ref in historical
        ),
    )
    return evidence, frozenset(card_sources)


def _historical_target_iv(contract: Any, guard: Any, root: Path, ref: str) -> Any:
    """Type an adjudication IV carded by a replan from its own committed tables."""
    from tools.reader_adjudications import (
        HISTORICAL_ATTESTATION,
        ReaderAdjudicationError,
        read_reader_adjudications,
    )

    physical, text = _committed_text(root, ref.rpartition("#")[0])
    try:
        binding = read_reader_adjudications(text, artifact_path=physical).get(
            ref.rpartition("#")[2]
        )
    except ReaderAdjudicationError as error:
        detail, route = untail(error)
        raise RoundCloseError(
            f"resume: historical target IV {ref}: {detail}; {next_step(route)}"
        ) from error
    closures = [
        cells[2].strip("` ")
        for line in guard._section(
            report_preflight._visible(text), HISTORICAL_ATTESTATION
        )
        if len(cells := guard._cells(line)) == 7
        and binding is not None
        and guard._extract_refs(cells[0]) == [binding["source"]]
        and guard._extract_refs(cells[1]) == [binding["card"]]
    ]
    if binding is None or len(closures) != 1:
        raise RoundCloseError(
            f"resume: historical target IV {ref} needs its reader adjudication and one closure attestation"
            f"; {next_step()}"
        )
    return contract.HistoricalTargetIVProvenance(
        adjudication_iv=ref,
        source=binding["source"],
        original_card=binding["card"],
        historical_closure=canonical_ref(closures[0]),
    )


def _remeasured_cards(check: Any, attempted: frozenset[str]) -> frozenset[str]:
    """Cards the verification measured outside the attempted set.

    Its own outcome rows are the measurement; draft preflight requires each to be
    declared in `Re-measured set`, and the contract admits only previously verified
    target cards. Legacy rows that abstained stay `not checked` and declare none.
    `attempted` is the implementation report's effective set
    (`finding_guard.effective_attempted_cards`), so a card the report's prose
    merely names stays a re-measurement and never becomes an attempt.
    """
    return (
        frozenset(
            card
            for card, outcome in check.verifications.items()
            if outcome != "not checked"
        )
        - attempted
    )


def _admitted_repair_selection(machine: Any) -> frozenset[str]:
    """The exact card set the next same-guide `/start-impl` must name.

    It is the contract's own admission selection — the latest measured
    partial/failed/blocked rows — and never `_dirty_target_cards`, which is the
    cumulative routing set: a card a committed report verified and a later one
    re-measured `partial` stays closed under the optimistic union, so routing
    omits it, while `begin_implementation_attempt` refuses any attempt without
    it. Measured on Asystent's 1146 head: routing `{IMPL-122,126,127}`,
    admission `{IMPL-122,126,127,129}`. Outside a dirty verification, or once
    only a target-IV replan may follow, no repair is admissible at all. The
    phase is compared through its own enum because each `_phase_contract()`
    load is a fresh module.
    """
    if (
        machine.phase is not type(machine.phase).VERIFY_DIRTY
        or machine._target_iv_replan_due()
    ):
        return frozenset()
    return frozenset(machine.required_implementation_cards())


def _repair_invocation(contract: Any, root: Path, machine: Any) -> str | None:
    """The one same-guide `/start-impl` command admission accepts, if any.

    Rendered by the contract from physical paths, the arguments a caller
    actually passes: `_dirty_target_cards` stays the cumulative routing set, and
    this names `_admitted_repair_selection`.
    """
    selection = _admitted_repair_selection(machine)
    head = machine.pointers.verification_chain_head
    if not selection or head is None:
        return None
    physical_guide = (
        artifact_file(root, machine.pointers.current_guide).relative_to(root).as_posix()
    )
    return str(
        contract.plan_implementation_invocation(
            route="repair",
            guide=physical_guide,
            repair_cards=frozenset(
                f"{physical_guide}#{card.rpartition('#')[2]}" for card in selection
            ),
            verification_feedback=artifact_file(root, head)
            .relative_to(root)
            .as_posix(),
            interface_gate_open=True,
        ).command
    )


def _target_iv_replan_route(
    contract: Any, root: Path, machine: Any, head: str | None
) -> str:
    """The lawful step a refused target-IV replan names (`OP-03`, v102, v153).

    Dirty cards come first: the same-guide repair the contract demands before
    any replan. Otherwise the replan is planned again from its source head at
    the package floor, the route `review-cycle` names for a target-IV replan.
    """
    return _repair_invocation(contract, root, machine) or (
        f"/impl-guide {head} {machine.pointers.severity_floor} --goal"
    )


def _prospective_ledger_text(
    root: Path, ledger: Path, cells: tuple[str, ...] | None
) -> str:
    """Read committed history, permitting only this exact pending appended row.

    This preserves observe's idempotent retry before commit without treating an
    edited historical row, different metadata or other pending ledger bytes as
    committed replay evidence.
    """
    path = ledger.resolve().relative_to(root).as_posix()
    if cells is None:
        return _committed_text(root, path)[1]
    head = git(root, "observe/ledger", "rev-parse", "HEAD")
    committed = _committed_blob(
        root,
        head,
        lifecycle_paths.physical_path(root, path),
        label="observe/ledger",
    ).decode("utf-8")
    current = ledger.read_text(encoding="utf-8")
    if current != committed:
        lines = committed.splitlines()
        _, end = _table_bounds(lines, LEDGER_HEADER, step="observe/ledger")
        lines.insert(end, _row(cells, step="observe/ledger"))
        if current != "\n".join(lines) + "\n":
            raise RoundCloseError(
                "observe/ledger: uncommitted ledger bytes differ from the exact "
                "prospective observation appended to committed history"
                f"; {next_step()}"
            )
    return committed


_LATE_READING: contextvars.ContextVar[list[tuple[RoundCloseError, list[Any]]]] = (
    contextvars.ContextVar("round_close_late_reading")
)


@contextmanager
def _late_reading_scope() -> Iterator[None]:
    """A post-stop reading of the newest row stands only once its replay stops.

    Until then the newest row's snapshot-less refusal stays the first truth, as
    it was before any retry: whatever else the retried replay raises gives way.
    """
    held: list[tuple[RoundCloseError, list[Any]]] = []
    token = _LATE_READING.set(held)
    try:
        yield
    except Exception:
        if held and not held[-1][1]:
            raise held[-1][0] from None
        raise
    finally:
        _LATE_READING.reset(token)


def _own_command(*arguments: object) -> str:
    """This tool's exact command line, run with the caller's own values."""
    tool = TOOLKIT_ROOT / "tools" / "round_close.py"
    return shlex.join(["python3", str(tool), *map(str, arguments)])


def _handover_route(
    contract: Any,
    blocked: Any,
    command: str,
    *,
    root: Path,
    report: str | None = None,
) -> str | None:
    """The exact command of the route ``blocked`` names, ``command`` the caller's own.

    `BOUND` names the budget amendment, then ``command``. `GLOBAL_GATE` names
    ``command`` with the one approved act binding ``report``; with none, or with
    several, the operator act route, naming every such act.
    """
    if blocked.route == contract.HandoverRoute.BUDGET_AMENDMENT:
        return NEXT_BUDGET_AMENDMENT.format(command=command)
    if blocked.route != contract.HandoverRoute.GLOBAL_GATE_RESUMPTION or not report:
        return None
    from tools import global_gate_resumption as resumption

    acts = resumption.binding_acts(root, report)
    if len(acts) == 1:
        return f"{command} {shlex.join(['--global-gate-resumption', acts[0]])}"
    if acts:
        listed = ", ".join(acts)
        return NEXT_GLOBAL_GATE_PICK.format(report=report, acts=listed, command=command)
    return NEXT_GLOBAL_GATE_ACT.format(report=report, command=command)


@read_scope()
@_late_reading_scope()
def resume_machine(
    *,
    root: Path,
    guide: str,
    verification: str,
    ledger: Path,
    outcomes: Sequence[str] = (),
    outcome_accounting: Mapping[str, Any] | None = None,
    global_gate_resumption: str | None = None,
    _pending_attempt: attempt_identity.AttemptIdentity | None = None,
    _prospective_observation: tuple[str, ...] | None = None,
    _prospective_open_set: frozenset[str] | None = None,
    _prospective_correction: Mapping[str, Any] | None = None,
    _effect_pending_only: bool = False,
    _replay_committed_scoped: bool = False,
) -> tuple[Any, dict[str, Any]]:
    """Reconstruct a committed Goal-package delivery through the oracle.

    The ledger's first observation supplies historical cost only. Each linked
    current-package implementation/verification pair is accepted once through
    the ordinary transitions. IV guides retain their direct verification source;
    EFF guides retain their outcome source and its closing verification. Closing
    outcomes are replayed before the guide they authorize, and typed IV/EFF guide
    admission preserves the existing budget. No verdict is imported from a
    bootstrap facts file. An automatic terminator the replay itself returns (a
    stall) leaves the machine BLOCKED with that reason; history after it refuses.
    `_effect_pending_only` retains replay and accounting checks while leaving the
    final current-open-set reconciliation to consumers that need a resume verdict.
    """
    root = root.resolve()
    # A BLOCKED handover's route ends with the caller's own command: `observe`
    # for its prospective row, which `resume` would refuse as unwritten.
    caller_command = (
        NEXT_OBSERVE.replace("<n>", _prospective_observation[0])
        if _prospective_observation is not None
        else _own_command(
            *("resume", "--root", root, "--guide", guide),
            *("--verification", verification, "--ledger", ledger),
            *(part for outcome in outcomes for part in ("--outcome", outcome)),
        )
        + (
            ""
            if outcome_accounting is None
            else " --outcome-accounting <accounting.json>"
        )
    )
    guard, contract = report_preflight._guard(), _phase_contract()
    guide, guide_text = _committed_text(root, guide)
    guide_id = canonical_ref(guide)
    package = _resume_package_tuple(guide_text)
    goal_path, goal_text = _committed_text(root, package["Goal doc"])
    if _resume_package_tuple(goal_text) != package:
        raise RoundCloseError(
            f"resume: guide and Goal package identity differ; {next_step()}"
        )
    parent = package["Parent cycle"]
    if parent != "none — standalone goal":
        parent_path, parent_text = _committed_text(root, parent)
        if _resume_package_tuple(parent_text) != package:
            raise RoundCloseError(
                f"resume: parent cycle package identity differs; {next_step()}"
            )
    bound = int(_package_field(goal_text, "Round bound") or "0")
    if parent != "none — standalone goal" and _package_field(
        parent_text, "Round bound"
    ) != str(bound):
        raise RoundCloseError(
            f"resume: parent cycle Round bound differs from Goal; {next_step()}"
        )
    roots = tuple(canonical_ref(p) for p in source_field(goal_text, "Source reports"))
    for source_path in roots:
        _committed_text(root, source_path)
    segments = _guide_segments(
        root,
        guide=guide,
        verification=verification,
        pending_attempt=_pending_attempt,
        package=package,
        roots=roots,
        bound=bound,
    )
    from tools import global_gate_resumption as resumption

    acts: dict[str, dict[str, Any]] = {}
    act_refs = set() if global_gate_resumption is None else {global_gate_resumption}
    resumption_links: list[tuple[str, str, str, str]] = []
    for segment in segments:
        for _, verify_text, implementation, impl_text, _ in segment.links:
            verify_ref = resumption.reference(verify_text)
            implementation_ref = resumption.reference(impl_text)
            if verify_ref != implementation_ref and (
                verify_ref is not None or implementation_ref is not None
            ):
                raise RoundCloseError(
                    "Global-gate resumption: implementation and verification must bind the same act"
                    f"; {next_step()}"
                )
            if verify_ref is not None:
                act_refs.add(verify_ref)
                resumption_links.append(
                    (verify_ref, verify_text, implementation, impl_text)
                )
    for ref in sorted(act_refs):
        act = resumption.read(root, ref)
        if act["report"] in acts:
            raise RoundCloseError(
                "Global-gate resumption: duplicate acts for one blocked report"
                f"; {next_step()}"
            )
        acts[act["report"]] = act
    acts_by_ref = {act["decision"]: act for act in acts.values()}
    for ref, verify_text, implementation, impl_text in resumption_links:
        act = acts_by_ref[ref]
        impl_source = tuple(map(canonical_ref, source_field(impl_text)))
        verify_source = tuple(
            map(
                canonical_ref,
                source_field(verify_text),
            )
        )
        if impl_source != (act["guide"], act["report"]) or verify_source != (
            act["guide"],
            canonical_ref(implementation),
            act["report"],
        ):
            raise RoundCloseError(
                "Global-gate resumption: successor reports do not follow the exact blocked attempt"
                f"; {next_step()}"
            )
        # The successor's round is the blocked attempt's + 1 by attempt order: its
        # implementation is new and its verification follows the blocked report.
        order = DELIVERY_ROUND_FIELD.search(impl_text)
        verify_order = DELIVERY_ROUND_FIELD.search(verify_text)
        if any(
            match is None or int(match[2]) != act["round_bound"]
            for match in (order, verify_order)
        ):
            raise RoundCloseError(
                "Global-gate resumption: successor reports must spend the next existing delivery round"
                f"; {next_step()}"
            )
    recovered_terminals: list[dict[str, str]] = []
    _refuse_verification_successor(root, verification)
    # observe's own chain tip: a fork it refuses is no head here either.
    _observation_verification_head(root, guide, guide_text, where="resume")
    if segments[-1].links:
        if _prospective_observation is None:
            _refuse_successor_guide(root, segments[-1].links[-1][0])
        else:
            _refuse_successor_guide(
                root,
                segments[-1].links[-1][0],
                ledger_text=ledger.read_text(encoding="utf-8"),
            )
    first = segments[0]
    artifact, _ = guard._artifact_from_text(first.physical, first.text)
    if artifact.errors:
        raise RoundCloseError(
            "resume: " + "; ".join(artifact.errors) + f"; {next_step()}"
        )
    cards = frozenset(card.key for card in artifact.cards)
    findings = frozenset(ref for card in artifact.cards for ref in card.sources)
    ledger_path = ledger.resolve().relative_to(root).as_posix()
    ledger_text = _prospective_ledger_text(root, ledger, _prospective_observation)
    if canonical_ref(
        (_package_field(ledger_text, "Cycle plan") or "").strip("`")
    ) != canonical_ref(parent):
        raise RoundCloseError(
            f"resume: ledger Cycle plan differs from package; {next_step()}"
        )
    _, _, rows = _register_rows(
        ledger_text.splitlines(), LEDGER_HEADER, step="resume/ledger"
    )
    if not rows:
        raise RoundCloseError(
            f"resume: ledger carries no bootstrap observation; {next_step()}"
        )
    if _prospective_observation is not None:
        candidate_row = list(_prospective_observation)
        recorded = [row for _, row in rows if row[0] == candidate_row[0]]
        if recorded:
            if recorded != [candidate_row] or rows[-1][1] != candidate_row:
                raise RoundCloseError(
                    "observe/ledger: candidate iteration already exists"
                    f"; {next_step(NEXT_OBSERVE)}"
                )
            _prospective_observation = None
        else:
            rows = [*rows, (-1, candidate_row)]
    baseline = _ledger_spent_rounds(ledger, rows[0][1])
    spent = _ledger_spent_rounds(ledger, rows[-1][1])
    # Every link's round is its attempt's position after the ledger's baseline;
    # a report's `Delivery round` ordinal never places an attempt.
    numbers = iter(
        attempt_rounds(
            [link[2] for segment in segments for link in segment.links],
            first=baseline + 1,
        )
    )
    segments = [
        replace(
            segment,
            links=tuple((*link[:4], next(numbers)) for link in segment.links),
        )
        for segment in segments
    ]
    if any(
        link[4] > int(match[2])
        for segment in segments
        for link in segment.links
        if (match := DELIVERY_ROUND_FIELD.search(link[1])) is not None
    ):
        raise RoundCloseError(
            "resume: verification needs a Delivery round within its recorded bound and the current package bound"
            f"; {next_step()}"
        )
    latest_row = dict(
        zip(
            _table_columns(ledger, LEDGER_HEADER, step="resume/ledger"),
            rows[-1][1],
            strict=True,
        )
    )
    latest_guide = canonical_ref(latest_row["Current guide"].strip("`"))
    admission_only = not segments[-1].links and len(segments) > 1
    if latest_guide != guide_id and not (
        admission_only and latest_guide == segments[-2].guide_id
    ):
        raise RoundCloseError(
            "resume: ledger Current guide differs from requested guide"
            f"; {next_step(NEXT_RESUME)}"
        )
    opened = (
        frozenset(_open_refs_or_empty(root))
        if _prospective_open_set is None
        else _prospective_open_set
    )
    analysis = guard.analyze(root)
    if analysis.errors:
        raise RoundCloseError(
            "resume: invalid finding identity: "
            + "; ".join(analysis.errors)
            + f"; {next_step()}"
        )
    aliases = analysis.finding_aliases
    decided = _decisions_by_identity(analysis)
    discharged = _discharged_cards(analysis)
    historical_opened = opened
    snapshot_history = None
    has_scoped_history = any(
        _committed_scoped_outcomes(root, report)
        for segment in segments
        for report, _, _, _, _ in segment.links
    )
    if (
        outcomes
        or has_scoped_history
        or any(segment.source_outcome is not None for segment in segments)
    ):
        _require_committed_lifecycle_corpus(root, boundary="resume: closing history")
        committed_rows = rows if _prospective_observation is None else rows[:-1]
        snapshot_history = _historical_outcome_snapshots(root, ledger, committed_rows)
        if _prospective_observation is not None:
            snapshot_history[int(_prospective_observation[0])] = (
                opened,
                AFTER_HEAD,
            )
        historical_opened = snapshot_history[int(rows[-1][1][0])][0]
    # An automatic terminator the oracle returns while replaying the ledger (a
    # stall, a scope gate) is the cycle's own terminal truth, not a replay defect:
    # it is kept with its real reason and nothing may follow it in the history.
    stopped: list[Any] = []
    late_refusal: RoundCloseError | None = None
    prospective_iteration = (
        None if _prospective_observation is None else int(_prospective_observation[0])
    )
    try:
        observations = _resume_observations(
            ledger,
            rows,
            historical_opened,
            aliases,
            None
            if snapshot_history is None
            else {key: value[0] for key, value in snapshot_history.items()},
            prospective=prospective_iteration,
        )
    except RoundCloseError as refusal:
        # No O(n+1) may follow a terminal stop, so the newest row is read as it
        # was recorded: its own committed snapshot, or, for a ledger that retains
        # none, the live set with each target it holds and a committed decision
        # has closed since read back. Kept only if the replay stops there and the
        # final reconcile moves no ref of this cycle but what `_closed_after_stop`
        # admits; a ref outside the cycle never refuses there.
        if snapshot_history is not None:
            raise
        retained = None
        # Without a committed snapshot, the decided-target reading below.
        if _prospective_observation is None:
            with suppress(RoundCloseError):
                retained = _historical_outcome_snapshots(root, ledger, rows[-1:])
        if retained is not None:
            stopping_set = retained[int(rows[-1][1][0])][0]
        else:
            late = (
                frozenset(
                    canonical_ref(ref)
                    for ref in _ledger_refs(latest_row["exact target subset"])
                    if decided.get(analysis.canonical_finding(canonical_ref(ref)))
                )
                - historical_opened
            )
            if not late:
                raise
            stopping_set = historical_opened | late
        try:
            observations = _resume_observations(
                ledger, rows, stopping_set, aliases, prospective=prospective_iteration
            )
        except RoundCloseError:
            raise refusal from None
        late_refusal = refusal
        _LATE_READING.get().append((refusal, stopped))
    from tools import observation_correction

    observations = observation_correction.project(
        root=root,
        ledger=ledger,
        observations=observations,
        prospective=_prospective_correction,
    )
    outcome_history = _ClosingOutcomeReplay(
        root,
        outcomes,
        outcome_accounting,
        ledger.resolve().relative_to(root).as_posix(),
        replay_committed_scoped=_replay_committed_scoped,
    )
    for segment in segments:
        for _, verify_text, _, _, _ in segment.links:
            payload, _ = report_preflight.admission_payload(verify_text)
            if payload is not None:
                receipt = json.loads(payload).get("direct_launch_receipt", {})
                if owner := receipt.get("no_history_run_id"):
                    if (
                        segment.source_outcome is not None
                        and owner in outcome_history.used_owners
                    ):
                        raise RoundCloseError(
                            "resume: effect verification needs a fresh independent owner"
                            f"; {next_step()}"
                        )
                    outcome_history.used_owners.add(owner)
    # A re-measurement reuses its predecessor's implementation: no new round.
    rounds = [
        link[4]
        for segment in segments
        for earlier, link in zip((None, *segment.links), segment.links, strict=False)
        if earlier is None or canonical_ref(earlier[2]) != canonical_ref(link[2])
    ]
    completed = rounds[-1] if rounds else baseline
    prospective = _prospective_observation is not None
    ledger_spent = spent
    linked_rounds = {
        canonical_ref(report): number
        for segment in segments
        for report, _, _, _, number in segment.links
    }
    act_resumed_rounds = {
        linked_rounds[act["report"]]
        for act in acts.values()
        if act["report"] in linked_rounds
    }
    unobserved_rounds = set(range(spent + 1, completed + 1))
    resumable_rounds = max(0, len(act_resumed_rounds) - 1)
    if (
        unobserved_rounds
        and not prospective
        and rounds == list(range(baseline + 1, completed + 1))
        and observations
        and spent > baseline
        and observations[-1]["delivery_round"] == spent
        and len(unobserved_rounds) <= resumable_rounds
    ):
        # The first act resumes the already-recorded blocked attempt; each
        # additional distinct blocked report covers one unobserved round. Keep
        # the ledger and its observations byte-identical.
        spent = completed
    if prospective and spent not in {completed, completed + 1}:
        raise RoundCloseError(
            "observe/lineage: observation must name the completed or next delivery round"
            f"; {next_step(NEXT_OBSERVE)}"
        )
    if rounds != list(range(baseline + 1, (completed if prospective else spent) + 1)):
        raise RoundCloseError(
            "resume: linked completed attempts do not cover ledger baseline + 1 through current cost"
            f"; {next_step()}"
        )
    index = {segment.guide_id: number for number, segment in enumerate(segments)}
    if len(segments) > 1:
        # Guide runs in the ledger follow the replan order; a row naming a guide
        # outside the reconstructed chain, or returning to an earlier guide, is
        # contradictory history rather than something to reorder.
        previous = 0
        for observation in observations:
            where = index.get(observation["guide"])
            if where is None or where < previous:
                raise RoundCloseError(
                    f"resume: O({observation['iteration']}) Current guide contradicts the replan chain"
                    f"; {next_step()}"
                )
            previous = where
        if observations[0]["guide"] != first.guide_id:
            raise RoundCloseError(
                "resume: bootstrap observation must name the chain's first guide"
                f"; {next_step()}"
            )
    context = contract.TerminalPackageContext(
        goal_doc=canonical_ref(goal_path),
        goal_sha256=hashlib.sha256(goal_text.encode()).hexdigest(),
        first_guide=canonical_ref(package["First guide"]),
        parent_cycle=canonical_ref(parent),
        entry_guide=first.guide_id,
        severity_floor=contract.SeverityFloor(package["Severity floor"]),
        start_profile=package["Start profile"],
        business_criterion_ids=tuple(
            row.split("|", 2)[1].strip() for row in _bc_rows(goal_text)
        ),
    )
    pointers = contract.PhasePointers(
        entry_projection=None,
        root_sources=roots,
        work_source=roots[0],
        effect_source=None,
        closure_guide=context.first_guide,
        current_guide=first.guide_id,
        outcome_pending=roots,
        severity_floor=context.severity_floor,
        target_open_refs=findings,
        global_open_set=observations[0]["open_set"],
        target_subset=findings,
        round_bound=bound,
    )
    if baseline:
        scope = contract.ContinuationResumeScope(
            package_identity=contract.ContinuationPackageIdentity(
                goal_doc=context.goal_doc,
                goal_sha256=context.goal_sha256,
                first_guide=context.first_guide,
                parent_cycle=context.parent_cycle,
                severity_floor=context.severity_floor,
                start_profile=context.start_profile,
                business_criterion_ids=context.business_criterion_ids,
            ),
            resume_guide=first.guide_id,
            resume_roots=roots,
            active_round_bound=bound,
            resume_cards=cards,
            target_findings=findings,
        )
        machine = contract.DeliveryPhaseMachine.rehydrate_committed_ledger_cost(
            bootstrap_pointers=pointers,
            resume_scope=scope,
            evidence=contract.CommittedLedgerCostEvidence(
                resume_scope=scope,
                ledger_path=ledger_path,
                ledger_commit=git(root, "resume/head", "rev-parse", "HEAD"),
                ledger_sha256=hashlib.sha256(ledger_text.encode()).hexdigest(),
                spent_rounds=baseline,
            ),
            terminal_context=context,
        )
    else:
        machine = contract.DeliveryPhaseMachine(
            pointers=pointers,
            target_cards=cards,
            target_findings=findings,
            terminal_context=context,
        )

    minimum_stall_window = machine.GLOBAL_STALL_WINDOW
    default_stall_window = str(minimum_stall_window)
    stall_window = _package_field(goal_text, "Stall window")
    effective_goal_stall = (
        default_stall_window if stall_window is None else stall_window
    )
    if parent != "none — standalone goal":
        parent_stall = _package_field(parent_text, "Stall window")
        effective_parent_stall = (
            default_stall_window if parent_stall is None else parent_stall
        )
        if effective_parent_stall != effective_goal_stall:
            raise RoundCloseError(
                f"resume: parent cycle Stall window differs from Goal; {next_step()}"
            )
    if stall_window is not None:
        if (
            not re.fullmatch(r"[0-9]+", stall_window)
            or int(stall_window) < minimum_stall_window
        ):
            raise RoundCloseError(
                "resume: Stall window must be an integer of at least "
                f"{minimum_stall_window}"
                f"; {next_step()}"
            )
        machine.GLOBAL_STALL_WINDOW = int(stall_window)

    observation_commit = None
    # Each guide's own card -> Source mapping, read once for the card closures.
    segment_sources: dict[int, dict[str, tuple[str, ...]]] = {}
    # Per card, the verification that last measured it `verified` and its commit.
    last_verified: dict[str, tuple[str, str | None]] = {}
    history_head = git(root, "resume/head", "rev-parse", "HEAD")
    verification_by_round: dict[int, str] = {}
    remeasured_by_round: dict[int, list[str]] = {}
    for segment in segments:
        for report, _, _, _, number in segment.links:
            if number in verification_by_round:
                remeasured_by_round.setdefault(number, []).append(report)
            verification_by_round.setdefault(number, report)
    # An observation replays after the last re-measurement of its round its
    # first write follows; one not yet committed, after the last.
    after_remeasurement: dict[int, int] = {}
    for observation in observations[1:]:
        later = remeasured_by_round.get(observation["delivery_round"], [])
        if observation["phase"] == "implement" or not later:
            continue
        iteration = int(observation.get("original_iteration", observation["iteration"]))
        try:
            row_commit = _row_commit(
                root, history_head, ledger=ledger_path, iteration=iteration
            )
        except RoundCloseError:
            row_commit = None
        after_remeasurement[int(observation["iteration"])] = sum(
            row_commit is None
            or _is_ancestor(
                root, _adding_commit(root, history_head, report), row_commit
            )
            for report in later
        )
    inside_round: set[int] = set()
    for observation in observations[1:]:
        if observation["phase"] == "implement":
            continue
        iteration = int(observation["iteration"])
        if _prospective_observation is not None and iteration == int(
            _prospective_observation[0]
        ):
            continue
        verification_report = verification_by_round.get(observation["delivery_round"])
        if verification_report is None:
            continue
        original_iteration = int(observation.get("original_iteration", iteration))
        if _observation_inside_round(
            root,
            history_head,
            ledger=ledger_path,
            iteration=original_iteration,
            phase=observation["phase"],
            verification=verification_report,
        ):
            inside_round.add(iteration)
    # The one predicate that attributes a ref to this cycle, for the replayed
    # observations and for the final reconcile alike.
    member = cycle_membership(
        root,
        frozenset(
            [
                canonical_ref(ref).rpartition("#")[0]
                for segment in segments
                for ref in REF_TOKEN.findall(segment.text)
            ]
            + list(roots)
        ),
        parent,
        package["Goal doc"],
    )

    def refuse_after_stop(what: str) -> None:
        if stopped:
            raise RoundCloseError(
                f"resume: {what} follows the terminal {stopped[0].stop_reason} stop; "
                "history after a stop is contradictory"
                f"; {next_step(NEXT_TERMINAL)}"
            )

    def replay_observations(where: int, number: int, remeasurement: int = 0) -> None:
        nonlocal observation_commit
        for observation in observations[1:]:
            if (
                after_remeasurement.get(int(observation["iteration"]), 0)
                != remeasurement
            ):
                continue
            observation_round = observation["delivery_round"]
            if (
                observation["phase"] == "implement"
                or observation["iteration"] in inside_round
            ):
                # Taken inside its round (an inner re-dispatch amendment needs
                # one), so it replays before that round's verification.
                observation_round -= 1
            elif prospective and observation_round == completed + 1:
                observation_round = completed
            if observation_round != number or (
                len(segments) > 1 and index[observation["guide"]] != where
            ):
                continue
            refuse_after_stop(f"O({observation['iteration']})")
            next_observation_commit = None
            if snapshot_history is not None:
                next_observation_commit = snapshot_history[
                    observation.get("original_iteration", observation["iteration"])
                ][1]
                if machine.phase in {
                    contract.Phase.VERIFY_CLEAN,
                    contract.Phase.OUTCOME,
                    contract.Phase.EFFECT_PLAN,
                    contract.Phase.VERIFY_DIRTY,
                }:
                    outcome_history.replay(
                        machine,
                        current_cycle_cost=number - baseline,
                        observation_commit=observation_commit,
                        before_commit=next_observation_commit,
                        scoped_only=machine.phase is contract.Phase.VERIFY_DIRTY,
                    )
                observation_commit = next_observation_commit
            row_iteration = int(
                observation.get("original_iteration", observation["iteration"])
            )
            prospective_row = (
                _prospective_observation is not None
                and row_iteration == int(_prospective_observation[0])
            )
            typed, opened = observation["target_subset"], observation["open_set"]
            subset_sets: dict[str, Any] = {
                "iteration": row_iteration,
                "typed": typed,
                "open_set": opened,
                "prior_targets": machine.pointers.target_open_refs,
                "held_target_ivs": frozenset(machine.open_target_ivs),
                "decision_closed": frozenset(machine._decision_closures),
                "below_floor": machine.below_floor_ivs,
                "global_gate_resumption": global_gate_resumption,
            }
            # A typed row's targets are refused here, all at once, with the one
            # lawful route the replay's own sets admit (pragmatic v165 CR-02).
            # G-250 promotion stays for committed history only: nothing hands a
            # verifier or a planner the IV a new row would promote (v117 CR-01).
            refusals = []
            if prospective_row:
                held = (
                    subset_sets["prior_targets"] | subset_sets["held_target_ivs"]
                ) & opened
                required = (
                    held - subset_sets["decision_closed"] - machine.below_floor_ivs
                )
                if departed := sorted(typed - opened):
                    refusals.append(
                        f"resume: O({row_iteration}) target or deltas contradict the "
                        f"recorded set; outside the set: {departed}; left but still "
                        f"held: {sorted(observation['left'] & opened)}"
                    )
                if named := typed & machine.below_floor_ivs:
                    refusals.append(
                        "observe: a target subset cannot name an IV held below the "
                        f"package severity floor ({machine.pointers.severity_floor}): "
                        + ", ".join(sorted(named))
                    )
                if closed := typed & subset_sets["decision_closed"]:
                    refusals.append(
                        "observe: a target subset cannot name a ref a committed "
                        "operator decision closed: " + ", ".join(sorted(closed))
                    )
                if required - typed:
                    refusals.append(
                        "ledger target subset must retain every still-open target "
                        f"ref; required {sorted(required)}"
                    )
            if refusals:
                raise RoundCloseError(
                    "; ".join(refusals)
                    + "; the replay admits this --target-subset list; "
                    + next_step(target_subset_route(**subset_sets))
                )
            if restored := observation.get("restored", frozenset()) - frozenset(
                machine.open_target_ivs
            ):
                raise RoundCloseError(
                    "observation-correction: correct-observation --restore names "
                    "only a held target IV; not held: "
                    + ", ".join(sorted(restored))
                    + "; "
                    + next_step(
                        target_subset_route(
                            **{
                                **subset_sets,
                                "typed": typed - observation["restored"],
                                "committed": True,
                            }
                        )
                        # Nothing held is omitted: the ledger resumes uncorrected.
                        or (
                            NEXT_RESUME if _prospective_correction is not None else None
                        )
                    )
                )
            snapshot = contract.IterationSnapshot.derive(
                iteration=observation["iteration"],
                previous_open=machine.pointers.global_open_set,
                current_open=observation["open_set"],
                target_subset=observation["target_subset"],
            )
            if snapshot_history is None and (
                snapshot.left != observation["left"]
                or snapshot.entered != observation["entered"]
            ):
                raise RoundCloseError(
                    "resume: ledger deltas differ from ordinary phase replay"
                    f"; {next_step()}"
                )
            if (
                snapshot_history is not None
                and segments[where].source_outcome is not None
                and machine.pointers.verification_chain_head is not None
            ):
                verification_commit = _adding_commit(
                    root,
                    history_head,
                    artifact_file(root, machine.pointers.verification_chain_head)
                    .relative_to(root)
                    .as_posix(),
                )
                assert (
                    observation_commit is not None
                )  # resolved from this snapshot above
                _require_history_order(
                    root,
                    verification_commit,
                    observation_commit,
                    where="effect verification/observation",
                )
            # An entering ref outside the cycle (an unrelated report's finding
            # committed while it runs) is carried in O(n) and reported, never
            # target work, so it owes no entering accounting and fires no scope
            # gate. Every ref of the cycle's own lineage keeps both.
            outside = frozenset(
                ref
                for ref in snapshot.entered
                if ref not in snapshot.target_subset
                and ref not in machine.terminal_target_lineage
                and ref not in outcome_history.consumed
                and not member(ref)
            )
            row_anchor: Callable[[str], str] = (
                (lambda head: head)
                if prospective_row
                else partial(
                    _row_commit,
                    root,
                    ledger=ledger_path,
                    iteration=observation.get(
                        "original_iteration", observation["iteration"]
                    ),
                )
            )
            if where not in segment_sources:
                guide_cards, _ = guard._artifact_from_text(
                    segments[where].physical, segments[where].text
                )
                segment_sources[where] = {
                    card.key: card.sources for card in guide_cards.cards
                }
            try:
                handover = machine.record_iteration(
                    snapshot,
                    outside_cycle_refs=outside,
                    entering_ref_accounting=_entering_accounting(
                        contract,
                        root,
                        snapshot.entered - outside,
                        number,
                        scoped_emitted=frozenset(outcome_history.scoped_emitted),
                        closing_emitted=frozenset(
                            outcome_history.consumed - outcome_history.scoped_emitted
                        ),
                        effect_accounting=outcome_history.typed,
                    ),
                    repair_cards=_admitted_repair_selection(machine),
                    decision_closures=_decision_closures(
                        contract,
                        root,
                        (
                            frozenset(machine.open_target_ivs)
                            | effect_pending_refs(machine)
                        )
                        - observation["open_set"],
                        decided,
                        analysis,
                        anchor=row_anchor,
                        where=f"O({observation['iteration']})",
                    ),
                    card_closures=_card_closures(
                        contract,
                        root,
                        machine,
                        segment_sources[where],
                        discharged,
                        decided,
                        analysis,
                        open_set=observation["open_set"],
                        anchor=row_anchor,
                    ),
                )
            except contract.ScopeViolation as error:
                if not str(error).startswith(
                    ("target subset must", "ledger target subset must")
                ):
                    raise
                # A committed row is mirrored by observe's pre-write replay, or
                # restored by correct-observation when it omitted a held target IV.
                route = target_subset_route(
                    **subset_sets, committed=not prospective_row
                )
                raise RoundCloseError(
                    f"{error}; "
                    + (
                        "the replay admits this --target-subset list"
                        if prospective_row
                        else "a committed row is corrected by correct-observation "
                        "(--restore puts back an omitted held target IV), and "
                        "observe refuses any other such row before it writes it"
                    )
                    + f"; {next_step(route)}"
                ) from None
            if handover is not None:
                stopped.append(handover)

    spent_before = baseline
    for where, segment in enumerate(segments):
        if where:
            refuse_after_stop(
                f"{'effect' if segment.source_outcome is not None else 'target-IV'} replan {segment.physical}"
            )
            if segment.source_outcome is not None:
                outcome_history.replay(
                    machine,
                    current_cycle_cost=spent_before - baseline,
                    observation_commit=observation_commit,
                )
                guide_artifact, _ = guard._artifact_from_text(
                    segment.physical, segment.text
                )
                if guide_artifact.errors:
                    raise RoundCloseError(
                        "resume: "
                        + "; ".join(guide_artifact.errors)
                        + f"; {next_step()}"
                    )
                evidence = contract.EffectReplanEvidence(
                    guide=segment.guide_id,
                    source_report=canonical_ref(segment.source_outcome),
                    card_sources={
                        card.key: frozenset(card.sources)
                        for card in guide_artifact.cards
                    },
                )
                if outcome_history.previous_commit is None:
                    raise RoundCloseError(
                        "resume: effect guide requires its committed closing outcomes"
                        f"; {next_step(NEXT_RESUME_OUTCOME)}"
                    )
                _require_history_order(
                    root,
                    outcome_history.previous_commit,
                    _adding_commit(root, history_head, segment.physical),
                    where="closing outcomes/effect guide",
                    strict=True,
                )
                try:
                    machine.accept_effect_guide(
                        evidence=evidence,
                        target_cards=frozenset(
                            card.key for card in guide_artifact.cards
                        ),
                        invocation_interface_cards=frozenset(),
                    )
                except contract.ContractViolation as error:
                    detail, next_route = untail(error)
                    raise RoundCloseError(
                        f"resume: effect replan {segment.physical}: {detail}"
                        f"; {next_step(next_route)}"
                    ) from error
            else:
                evidence, replan_cards = _target_iv_replan(
                    contract, guard, root, segment
                )
                closures = _decision_closures(
                    contract,
                    root,
                    frozenset(machine.open_target_ivs)
                    - frozenset().union(*evidence.card_sources.values()),
                    decided,
                    analysis,
                    anchor=partial(_adding_commit, root, path=segment.physical),
                    where=f"target-IV replan {segment.physical}",
                )
                try:
                    machine.accept_target_iv_guide(
                        evidence=evidence,
                        target_cards=replan_cards,
                        invocation_interface_cards=frozenset(),
                        decision_closures=closures,
                    )
                except contract.ContractViolation as error:
                    detail, next_route = untail(
                        error,
                        _target_iv_replan_route(
                            contract, root, machine, segment.source_head_physical
                        ),
                    )
                    raise RoundCloseError(
                        f"resume: target-IV replan {segment.physical} from {segment.source_head_physical}: {detail}"
                        f"; {next_step(next_route)}"
                    ) from error
        replay_observations(where, spent_before)
        previous_link: tuple[str, int, int] | None = None
        for report, verify_text, implementation, impl_text, number in segment.links:
            refuse_after_stop(f"delivery round {number}")
            remeasurement = (
                previous_link[2] + 1
                if previous_link is not None
                and previous_link[0] == canonical_ref(implementation)
                else 0
            )
            previous_link = (canonical_ref(implementation), number, remeasurement)
            if segment.source_outcome is not None:
                guide_commit = _adding_commit(root, history_head, segment.physical)
                impl_commit = _adding_commit(root, history_head, implementation)
                verify_commit = _adding_commit(root, history_head, report)
                _require_history_order(
                    root, guide_commit, impl_commit, where="effect guide/implementation"
                )
                _require_history_order(
                    root,
                    impl_commit,
                    verify_commit,
                    where="effect implementation/verification",
                )
            impl, _ = guard._artifact_from_text(implementation, impl_text)
            check, _ = guard._artifact_from_text(report, verify_text)
            if impl.errors or check.errors:
                raise RoundCloseError(
                    "resume: "
                    + "; ".join(impl.errors + check.errors)
                    + f"; {next_step()}"
                )
            # Every link was read by `_committed_text`, so the report is history
            # and its attempted set is its Card results, whatever shape its
            # attempted-card field was committed in.
            selection = guard.effective_attempted_cards(impl, committed=True)
            corrections = attempt_measurement_corrections(
                root,
                segment.physical,
                machine.pointers.verification_chain_head or "none",
                impl_text,
            )
            # `repair-preflight --parked` admits an attempt omitting exactly the
            # dirty cards committed decision-register entries park (R6, OP-27) and
            # records none of them, so they are read back as committed when this
            # attempt's report was added; a card no such entry parks stays required.
            omitted = _admitted_repair_selection(machine) - selection
            parked_cards: tuple[Any, ...] = ()
            if omitted:
                from tools.round_evidence import committed_parked_cards

                parked_cards = tuple(
                    contract.ParkedDecisionCard(**row)
                    for row in committed_parked_cards(
                        root,
                        segment.physical,
                        omitted,
                        _adding_commit(root, history_head, implementation),
                    )
                )
            if snapshot_history is not None:
                # A scoped measurement binds the head it was admitted at; repair
                # advancing the head leaves its completion valid (review-cycle).
                outcome_history.replay(
                    machine,
                    current_cycle_cost=spent_before - baseline,
                    observation_commit=observation_commit,
                    scoped_only=True,
                )
            blocked = (
                None
                if remeasurement
                else machine.begin_implementation_attempt(
                    guide=segment.guide_id,
                    attempted_cards=selection,
                    measurement_corrections=corrections,
                    parked_cards=parked_cards,
                )
            )
            if blocked is not None:
                route = _handover_route(contract, blocked, caller_command, root=root)
                raise RoundCloseError(
                    "resume: " + blocked.render() + "\n" + handover_step(blocked, route)
                )
            prior_head = machine.pointers.verification_chain_head
            if not remeasurement:
                machine.accept_implementation(
                    contract.ImplementationEvidence(
                        report=canonical_ref(implementation),
                        guide=segment.guide_id,
                        order=number,
                        attempted_cards=selection,
                        feedback_verification=prior_head,
                        report_role=(
                            "implementation"
                            if _is_implementation_report(implementation, impl_text)
                            else "other"
                        ),
                    )
                )
            target_ivs = _verification_ivs(
                guard, verify_text, report, segment.guide_id, aliases
            )
            closures = _decision_closures(
                contract,
                root,
                frozenset(machine.open_target_ivs) - frozenset(target_ivs),
                decided,
                analysis,
                anchor=partial(_adding_commit, root, path=report),
                where=f"verification {report}",
            )
            measured = _measured_commit(verify_text)
            blocked = machine.accept_verification(
                contract.VerificationEvidence(
                    report=canonical_ref(report),
                    guide=segment.guide_id,
                    implementation_report=canonical_ref(implementation),
                    implementation_order=number,
                    previous_verification_report=prior_head,
                    outcomes=check.verifications,
                    target_open_ivs=target_ivs,
                    holistic_ivs=frozenset(
                        ref for ref, cards in target_ivs.items() if not cards
                    ),
                    iv_severities=_verification_iv_severities(
                        contract, guard, verify_text, report, aliases
                    ),
                    global_checks=_verification_global_checks(contract, verify_text),
                    measurement_corrections_checked=_measurement_corrections_checked(
                        verify_text
                    ),
                    measurement_dependencies_checked=checked_dependencies(
                        verify_text, corrections
                    ),
                    remeasured_cards=_remeasured_cards(check, selection),
                ),
                decision_closures=closures,
                remeasurement=bool(remeasurement),
                unchanged_scope=_unchanged_scope_evidence(
                    contract,
                    root,
                    segment.text,
                    canonical_ref(report),
                    measured,
                    check.verifications,
                    machine.cumulative_outcomes,
                    last_verified,
                ),
            )
            if blocked is None:
                last_verified.update(
                    (card, (canonical_ref(report), measured))
                    for card, outcome in check.verifications.items()
                    if outcome == str(contract.CardOutcome.VERIFIED)
                )
            else:
                recovery_act = acts.pop(canonical_ref(report), None)
                if recovery_act is None:
                    route = _handover_route(
                        contract, blocked, caller_command, root=root, report=report
                    )
                    raise RoundCloseError(
                        "resume: "
                        + blocked.render()
                        + "\n"
                        + handover_step(blocked, route)
                    )
                machine = machine.resume_global_gate(
                    contract.GlobalGateResumption(
                        **{
                            key: recovery_act[key]
                            for key in (
                                "decision",
                                "guide",
                                "report",
                                "implementation_report",
                                "implementation_order",
                                "round_bound",
                                "failed_global_checks",
                                "kept_verdicts",
                            )
                        }
                    )
                )
                recovered_terminals.append(
                    {
                        "kind": recovery_act["kind"],
                        "decision": recovery_act["decision"],
                        "blocked_report": canonical_ref(report),
                        "terminal": blocked.render(),
                    }
                )
            replay_observations(where, number, remeasurement)
            spent_before = number
    if acts:
        raise RoundCloseError(
            "Global-gate resumption: stale act does not match a GLOBAL_GATE in this chain"
            f"; {next_step()}"
        )
    if machine._last_ledger_iteration != observations[-1]["iteration"]:
        raise RoundCloseError(
            "resume: a ledger observation has no matching completed delivery round"
            f"; {next_step()}"
        )
    if stopped:
        # An attempt fed by the stopped head is one more round after the stop,
        # verified or not. Its Source is read as the report contract binds it,
        # reader-visible and standalone, so a commented, quoted or struck example
        # can neither hide the attempt nor stand in for its Source; an attempt on
        # the stopped guide with no such Source cannot be placed, and refuses too.
        feedback = [
            machine.pointers.current_guide,
            canonical_ref(machine.pointers.verification_chain_head or "none"),
        ]
        for candidate in _tracked(
            root,
            *IMPLEMENTATION_REPORT_PATTERNS,
        ):
            text = lifecycle_paths.read_artifact(
                root,
                lifecycle_paths.physical_path(root, candidate),
                encoding="utf-8",
            )
            if not _is_implementation_report(candidate, text):
                continue
            named = [
                [canonical_ref(ref) for ref in source_entries(value)]
                for value in report_preflight.standalone_sources(text)
            ]
            if feedback in named:
                refuse_after_stop(f"implementation report {candidate}")
            if named:
                continue
            attempt, _ = guard._artifact_from_text(candidate, text)
            if any(
                canonical_ref(card.rpartition("#")[0]) == feedback[0]
                for card in attempt.results
            ):
                raise RoundCloseError(
                    f"resume: implementation report {candidate} records cards of the "
                    "stopped guide under no reader-visible Source; after the terminal "
                    f"{stopped[0].stop_reason} stop its place in the history cannot "
                    "be read"
                    f"; {next_step()}"
                )
    outcome_history.replay(
        machine=machine,
        current_cycle_cost=len(rounds),
        observation_commit=observation_commit,
    )
    outcome_summary = outcome_history.summary()
    if machine.phase is contract.Phase.EFFECT_PLAN:
        _refuse_successor_guide(root, machine.outcomes.effect_pending[0].source_report)
    # The reconcile covers only the cycle's own refs, in both directions: those
    # `cycle_membership` attributes to it and every target its replay admitted.
    # A ref outside the cycle never refuses, whether it opened or closed since the
    # last observation, and each one still open is reported.
    lineage = machine.terminal_target_lineage
    own = {
        ref: ref in lineage or member(ref)
        for ref in opened | machine.pointers.global_open_set
    }
    outside = frozenset(ref for ref in opened if not own[ref])
    moved = frozenset(
        ref for ref in opened ^ machine.pointers.global_open_set if own[ref]
    )
    closed_after_stop = (
        _closed_after_stop(
            contract,
            root,
            machine,
            moved,
            decided,
            analysis,
            reason=str(stopped[0].stop_reason),
            ledger=ledger_path,
            iteration=int(
                observations[-1].get(
                    "original_iteration", observations[-1]["iteration"]
                )
            ),
        )
        if stopped and moved and (late_refusal or not _effect_pending_only)
        else ()
    )
    if late_refusal is not None and not stopped:
        raise late_refusal
    if late_refusal is not None and moved and not closed_after_stop:
        n = int(rows[-1][1][0])
        raise RoundCloseError(
            f"resume: this cycle's open set moved after the terminal "
            f"{stopped[0].stop_reason} stop at O({n}): {', '.join(sorted(moved))}; "
            "only a held target ref closed by a decision first written after "
            f"O({n}) may leave, and no observation may follow a stop"
            f"; {next_step()}"
        )
    if not _effect_pending_only and moved and not closed_after_stop:
        n = max(int(row[0]) for _, row in rows)  # no O(n+1) after a stop or in observe
        hint = f"; the open set changed since O({n}); write O({n + 1}) with round_close.py observe first"
        route = (
            None if stopped or prospective else NEXT_OBSERVE.replace("<n>", str(n + 1))
        )
        raise RoundCloseError(
            "resume/outcome: replay does not reconcile the current canonical open set"
            + ("" if stopped or prospective else hint)
            + f"; {next_step(route)}"
        )
    verified = sorted(
        card
        for card, outcome in machine.cumulative_outcomes.items()
        if outcome is contract.CardOutcome.VERIFIED
    )
    dirty = sorted(machine._dirty_target_cards())
    selection = sorted(_admitted_repair_selection(machine))
    head = machine.pointers.verification_chain_head
    # A spent bound admits no attempt, so it gets no command beside
    # `next_attempt: null`; the selection stays.
    repair_invocation = (
        _repair_invocation(contract, root, machine)
        if not stopped and spent < bound
        else None
    )
    replan_due = (
        spent < bound
        and str(machine.phase) == str(contract.Phase.VERIFY_DIRTY)
        and machine._target_iv_replan_due()
    )
    # A cycle ends at a clean chain plus achieved closing outcomes: every root
    # accounted for, no EFF queued, no target ref open. No terminal is owed.
    cycle_complete = bool(
        outcomes
        and machine.outcomes.empty
        and not machine.pointers.target_open_refs
        and not dirty
        and not stopped
    )
    effect_refs = effect_pending_refs(machine)
    found = [] if outcomes else sorted(_committed_closing_outcomes(root, head or ""))
    unadmitted_writer = _unadmitted_writer_deviation_records(
        [
            (implementation, impl_text)
            for segment in segments
            for _, _, implementation, impl_text, _ in segment.links
        ]
    )
    return machine, {
        "schema": "round-close-resume-v1",
        **outcome_summary,
        "unadmitted_writer": unadmitted_writer,
        "global_gate_resumptions": recovered_terminals,
        "recovery_feedback_is_semantic_verification": False,
        "outcome_pending": list(machine.outcomes.root_pending),
        "effect_pending": [
            {
                "branch_origin": item.branch_origin,
                "source_report": item.source_report,
                "refs": [ref for ref in item.refs if ref in effect_refs],
            }
            for item in machine.outcomes.effect_pending
            if any(ref in effect_refs for ref in item.refs)
        ],
        "guide": guide,
        "phase": str(machine.phase),
        "stop_reason": str(stopped[0].stop_reason) if stopped else None,
        "verification_head": None
        if head is None
        else artifact_file(root, head).relative_to(root).as_posix(),
        "guide_chain": [
            {
                "guide": segment.physical,
                "source_verification": segment.source_head_physical,
                **(
                    {"source_outcome": segment.source_outcome}
                    if segment.source_outcome is not None
                    else {}
                ),
                "head": segment.links[-1][0] if segment.links else None,
                "rounds": [link[4] for link in segment.links],
            }
            for segment in segments
        ],
        "verified": verified,
        "dirty": dirty,
        "repair_selection": selection,
        "repair_invocation": repair_invocation,
        "open_target_ivs": sorted(machine.open_target_ivs),
        "closed_after_stop": {
            closure.ref: closure.decision_report for closure in closed_after_stop
        },
        "open_below_floor_ivs": sorted(machine.below_floor_ivs & opened),
        "open_historical_ivs": sorted(machine._open_historical_ivs()),
        "historical_iv_copies": dict(sorted(aliases.items())),
        "ledger_iteration": machine._last_ledger_iteration,
        "raw_ledger_iteration": max(int(row[0]) for _, row in rows),
        "next_observation_iteration": max(int(row[0]) for _, row in rows) + 1,
        "open_set_digest": open_set_digest(machine.pointers.global_open_set),
        "open_set_cardinality": len(machine.pointers.global_open_set),
        "historical_rounds": baseline,
        "completed_current_rounds": len(rounds),
        "ledger_observed_spent_rounds": ledger_spent,
        "spent_rounds": spent,
        "round_bound": bound,
        "budget_state": "exhausted" if spent >= bound else "available",
        "next_attempt": spent + 1 if spent < bound and not stopped else None,
        "open_counts": {
            prefix: sum(f"#{prefix}-" in ref for ref in opened)
            for prefix in ("OP", "IV", "EFF")
        },
        "open_outside_cycle": sorted(outside),
        "cycle_complete": cycle_complete,
        "next_action": (
            f"{str(stopped[0].stop_reason).upper()}: {stopped[0].next_action}; "
            "no further attempt is admitted"
            if stopped
            else "BOUND: no further attempt without an operator-approved budget"
            if admission_only and spent >= bound
            else "admitted EFF replan: first attempt of the new guide"
            if admission_only and segments[-1].source_outcome is not None
            else "admitted target-IV replan: first attempt of the new guide"
            if admission_only
            else f"closing outcome committed, launch none: rerun resume with --outcome for each, in root order: {', '.join(found)}"
            if found and machine.outcomes.root_pending
            else "after the committed post-verification O(n) observation, launch "
            f"/outcome-review {machine.outcomes.root_pending[0]} {verification} "
            "with wave_driver.py launch-outcome --collection <each close-round collect.json of --guide's own waves> "
            "--collection <launch-verify collect-final.json>"
            if machine.phase in {contract.Phase.VERIFY_CLEAN, contract.Phase.OUTCOME}
            and machine.outcomes.root_pending
            else "fresh independent closing outcome required for the verified effect branch"
            if machine.phase is contract.Phase.VERIFY_CLEAN
            and machine.outcomes.effect_pending
            else "continue the remaining original root outcomes before effect work"
            if outcomes and machine.outcomes.root_pending
            else "plan the remaining emitted effects; success is not established"
            if machine.phase is contract.Phase.EFFECT_PLAN
            else "cycle complete: clean verification chain and achieved closing outcomes; "
            "no terminal is owed (an attestation runs only on operator request)"
            if cycle_complete
            else "closing outcomes consumed; open target refs or dirty cards remain, so the cycle is not complete"
            if outcomes and machine.outcomes.empty
            else "BOUND: no further attempt without an operator-approved budget"
            if spent >= bound
            else "target-IV replan required: commit a new guide sourcing this verification head, then prepare its first "
            "wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only"
            if replan_due
            else "same-guide selective repair; validate any measurement-correction supplement before admitting the attempt"
        ),
        "launch_admitted": False,
    }


def resume(
    *,
    root: Path,
    guide: str,
    verification: str,
    ledger: Path,
    outcomes: Sequence[str] = (),
    outcome_accounting: Mapping[str, Any] | None = None,
    global_gate_resumption: str | None = None,
) -> dict[str, Any]:
    return resume_machine(
        root=root,
        guide=guide,
        verification=verification,
        ledger=ledger,
        outcomes=outcomes,
        outcome_accounting=outcome_accounting,
        global_gate_resumption=global_gate_resumption,
    )[1]


# --- progress display (OP-02, round 29) ----------------------------------------------
#
# `progress-status/SKILL.md` publishes one three-part display — header, `**ELI5:**`
# line, value block with eleven fixed rows — and until this round only a session
# script could render it. This renderer derives every figure from committed
# artifacts and the guard: the guide's own card headings and `**Wave:**` fields, the
# chain's implementation and verification reports, the goal doc, `finding_guard.py
# cards` and `open`. A row it cannot derive prints `unavailable` with the artifact
# that would fill it; nothing is estimated and nothing is passed in.
PROGRESS_LEVELS = (
    "plan",
    "wave / stage",
    "repair round",
    "outcome round",
    "cards",
    "open — repository",
    "open — this cycle",
    "taken this round",
    "closed this cycle",
    "added this cycle",
    "rounds",
)
PROGRESS_TABLE_HEADER = (
    "| Level | Position | Done | Of | % | Read from | Unavailable — reason |\n"
    "|---|---|---:|---:|---:|---|---|"
)
FIELD_VALUE = re.compile(
    r"^(?:- )?\*\*(?P<label>[^*\n]+?):\*\*[ \t]*(?P<value>.*)$", re.MULTILINE
)
WAVE_FIELD = re.compile(r"\*\*Wave:\*\*\s*(\d+)")
DELIVERY_ROUND_FIELD = re.compile(r"\*\*Delivery round:\*\*\s*(\d+)\s+of\s+(\d+)")
REPORT_STAMP = re.compile(r"-(\d{8}-\d{4})\.md$")
GUARD_CARD_ROW = re.compile(
    r"^\| `([^`]+)` \| ([^|]*?) \| ([^|]*?) \| ([^|]*?) \|$", re.MULTILINE
)
CARD_REF_ROW = re.compile(r"^\| `([^`]+#IMPL-\d+)` \|", re.MULTILINE)
REF_TOKEN = re.compile(r"docs/[^`\s|]+\.md#[A-Z]+-\d+")
BACKTICKED = re.compile(r"`([^`]+)`")


def source_entries(value: str | None) -> tuple[str, ...]:
    """The one grammar of a lifecycle Source value: its code spans, else its comma-split items.

    `impl-guide`'s template and `references/goal-loop.md` write a guide's
    `**Source:**` bare; delivery reports write a backticked tuple. Every reader
    of a guide, report, Goal or Handoff Source reads through here, so the two
    surface forms can never mean different things to different readers
    (`tests/test_source_field_census.py`).
    """
    text = value or ""
    return tuple(BACKTICKED.findall(text)) or tuple(
        part.strip() for part in text.split(",") if part.strip()
    )


def goal_source_roots(value: str | None) -> tuple[str, ...]:
    """A Goal's ordered `**Source reports:**` paths, backticked or bare.

    `references/goal-loop.md` copies them from the first guide's bare `**Source:**`.
    """
    return source_entries(value)


@dataclass(frozen=True)
class ProgressRow:
    level: str
    position: str
    done: int | None
    of: int | None
    read_from: str
    reason: str = "—"

    def cells(self) -> tuple[str, ...]:
        if self.done is None or self.of is None:
            done = "—" if self.done is None else str(self.done)
            of = "—" if self.of is None else str(self.of)
            percent = "—"
        else:
            done, of = str(self.done), str(self.of)
            percent = "n/a" if self.of == 0 else f"{round(self.done / self.of * 100)}%"
        return (
            self.level,
            self.position,
            done,
            of,
            percent,
            self.read_from,
            self.reason,
        )


def _field(text: str, label: str) -> str | None:
    for match in FIELD_VALUE.finditer(text):
        if match.group("label").strip() == label:
            return match.group("value").strip()
    return None


#: Field labels whose value is a lifecycle Source tuple, read as one logical field.
SOURCE_FIELD_LABELS = frozenset({"Source", "Source reports"})


def _continued_value(text: str, match: re.Match[str]) -> str:
    """A FIELD_VALUE match's value plus its soft-wrapped continuation lines.

    The continuation ends where `finding_guard` ends a card's Source group: a
    blank line, a block opener, or the next bold field label.
    """
    guard = report_preflight._guard()
    parts = [match.group("value").strip()]
    for line in text[match.end() :].split("\n")[1:]:
        if (
            not line.strip()
            or guard.BLOCK_OPENER.match(line)
            or guard.CARD_FIELD.match(line)
        ):
            break
        parts.append(line.strip())
    return " ".join(part for part in parts if part)


def _logical_field(text: str, label: str) -> str | None:
    """`_field`'s first match plus its soft-wrapped continuation lines."""
    for match in FIELD_VALUE.finditer(text):
        if match.group("label").strip() == label:
            return _continued_value(text, match)
    return None


def source_field(text: str, label: str = "Source") -> tuple[str, ...]:
    """The entries of *text*'s first `**{label}:**` field, read as one logical field."""
    return source_entries(_logical_field(text, label))


def _unquoted(value: str | None) -> str | None:
    if value is None:
        return None
    match = BACKTICKED.search(value)
    stripped = (match.group(1) if match is not None else value).strip()
    return None if stripped.lower() in {"", "none"} else stripped


def _tracked(root: Path, *patterns: str) -> list[str]:
    listed = run_step(
        "progress/ls-files", ["git", "-C", str(root), "ls-files", "-z", "--", *patterns]
    )
    return sorted(
        {
            path
            for path in listed.split("\0")
            if path and _glob_role_admits(path, patterns)
        }
    )


_SCOPED_GUARD_OUTPUTS: dict[tuple[Path, str], str] = {}


@contextmanager
def _scoped_guard_outputs(root: Path) -> Iterator[None]:
    """Run ``finding_guard.analyze`` once for ``open``, ``cards``, and ``closed``.

    Any error falls back to the ordinary subprocess path so every refusal site
    and error rendering stays byte-identical. Nothing persists past exit.
    """
    resolved = root.resolve()
    if any(cached_root == resolved for cached_root, _ in _SCOPED_GUARD_OUTPUTS):
        yield
        return
    added: list[tuple[Path, str]] = []
    try:
        try:
            _fg = importlib.import_module("references.finding_guard")
        except ImportError:
            _fg = report_preflight._guard()
        analysis = _fg.analyze(resolved)
        if not analysis.errors:
            for name, printer in (
                ("open", _fg._print_open),
                ("cards", _fg._print_cards),
                ("closed", _fg._print_closed),
            ):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    printer(analysis)
                key = (resolved, name)
                _SCOPED_GUARD_OUTPUTS[key] = buf.getvalue()
                added.append(key)
    except Exception:
        pass
    try:
        yield
    finally:
        for key in added:
            _SCOPED_GUARD_OUTPUTS.pop(key, None)


def _guard_output(root: Path, command: str) -> str:
    cached = _SCOPED_GUARD_OUTPUTS.get((root.resolve(), command))
    if cached is not None:
        return cached
    return run_step(
        f"progress/{command}",
        [
            _python(),
            str(TOOLKIT_ROOT / "references" / "finding_guard.py"),
            command,
            "--root",
            str(root),
        ],
    )


def _stamp(path: str) -> str:
    match = REPORT_STAMP.search(path)
    return match.group(1) if match is not None else ""


def guard_card_states(root: Path, guide: str) -> dict[str, tuple[str, str, str]]:
    """Each card's `(outcome, attempted, verified)` from `finding_guard.py cards`."""

    states: dict[str, tuple[str, str, str]] = {}
    for ref, outcome, attempted, verified in GUARD_CARD_ROW.findall(
        _guard_output(root, "cards")
    ):
        if canonical_ref(ref).startswith(f"{canonical_ref(guide)}#"):
            states[ref.rpartition("#")[2]] = (
                outcome.strip(),
                attempted.strip(),
                verified.strip(),
            )
    return states


def _open_refs_or_empty(root: Path) -> tuple[str, ...]:
    return open_refs(root)


def _closed_refs(root: Path) -> tuple[str, ...]:
    return tuple(dict.fromkeys(REF_TOKEN.findall(_guard_output(root, "closed"))))


def cycle_membership(
    root: Path,
    sources: frozenset[str],
    parent_cycle: str,
    goal_doc: str | None = None,
) -> Callable[[str], bool]:
    """The one predicate that attributes an open ref to a Review Cycle.

    A ref is the cycle's own when its report is one of ``sources``, or when it is
    an ``IV-``/``EFF-`` ref whose report names this cycle as ``Parent cycle``. A
    standalone goal shares that sentinel with every other one, so ``goal_doc``
    must then also equal the report's own ``Goal doc``.
    """

    def in_cycle(ref: str) -> bool:
        report = canonical_ref(ref).rpartition("#")[0]
        if report in sources:
            return True
        if not ref.rpartition("#")[2].startswith(("IV-", "EFF-")):
            return False
        text = artifact_file(root, report).read_text(encoding="utf-8")
        parent = _unquoted(_field(text, "Parent cycle"))
        if canonical_ref(parent or "") != canonical_ref(parent_cycle):
            return False
        if goal_doc is None or parent_cycle != "none — standalone goal":
            return True
        recorded = _unquoted(_field(text, "Goal doc"))
        return canonical_ref(recorded or "") == canonical_ref(goal_doc)

    return in_cycle


def _report_texts(root: Path, paths: Sequence[str]) -> dict[str, str]:
    return {
        path: lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, path), encoding="utf-8"
        )
        for path in paths
    }


def _continued_initial_attempt(
    root: Path, old: str, path: str, texts: Mapping[str, str]
) -> bool:
    """Prove a changed result through the existing committed operator grant.

    This is the same unfinished INITIAL attempt, not a free implementation
    round. History is measured at the successor's first write; a later real
    verification must not invalidate the continuation it just verified.
    """
    from tools import inner_redispatch as budget

    sources = source_field(texts[old])
    # Only an initial attempt, fed by no verification, continues.
    if attempt_identity.report_identity(sources, None, ()).feedback != ("none",):
        return False
    # The ledger's rows name the guide's physical path; the Source may spell either root.
    guide = artifact_file(root, sources[0]).relative_to(root.resolve()).as_posix()
    try:
        package = _resume_package_tuple(texts[old])
        if package != _resume_package_tuple(texts[path]):
            raise RoundCloseError(
                f"continuation report changes its package identity; {next_step()}"
            )
    except RoundCloseError as error:
        detail, route = step_route(str(error), None)
        raise RoundCloseError(
            f"progress/supersession: {path} continuation refused: {detail}"
            f"; {next_step(route)}"
        ) from error
    try:
        head = _read_git(root, "supersession/head", "rev-parse", "HEAD")
        committed = _head_texts(
            root, IMPLEMENTATION_REPORT_PATTERNS, at=head, implementation_only=True
        )
        cutoff = head
        if path in committed:
            if committed[path] != texts[path]:
                raise RoundCloseError(
                    f"continuation successor changed after publication; {next_step()}"
                )
            cutoff = _adding_commit(root, head, path)
            if (
                _committed_blob(
                    root,
                    cutoff,
                    lifecycle_paths.committed_physical_path(root, cutoff, path),
                    label="supersession/first-write",
                )
                != texts[path].encode()
            ):
                raise RoundCloseError(
                    "continuation successor was rewritten after its first write"
                    f"; {next_step()}"
                )
        ledgers = budget.cycle_ledgers(root, package["Parent cycle"], tree=cutoff)
        if len(ledgers) != 1:
            raise RoundCloseError(
                f"continuation cutoff {cutoff} needs one live ledger; found {len(ledgers)}"
                f"; {next_step()}"
            )
        ledger = ledgers[0]
        cutoff_text = _read_git(
            root, "supersession/cutoff-ledger", "show", f"{cutoff}:{ledger}"
        )
        grants = [
            row
            for row in budget._amendments(cutoff_text)
            if row[:2] == (guide, "initial")
            and canonical_ref(row[7].rpartition("@")[0]) == canonical_ref(old)
        ]
        if not grants:
            raise RoundCloseError(
                "continuation has no operator grant for the failed initial report at its cutoff"
                f"; {next_step()}"
            )
        original_refs = {grant[7] for grant in grants}
        if len(original_refs) != 1:
            raise RoundCloseError(
                "continuation grants do not name one immutable failed report revision"
                f"; {next_step()}"
            )
        original_head = _require_sha(
            grants[0][7].rpartition("@")[2], label="continuation original report commit"
        )
        if (
            _committed_blob(
                root,
                original_head,
                lifecycle_paths.committed_physical_path(root, original_head, old),
                label="supersession/original",
            )
            != texts[old].encode()
        ):
            raise RoundCloseError(
                f"continuation original report changed; {next_step()}"
            )
        original, _ = report_preflight._guard()._artifact_from_text(old, texts[old])
        if original.errors or not set(original.results.values()) & {
            "failed",
            "blocked",
        }:
            raise RoundCloseError(
                f"continuation requires a failed initial report; {next_step()}"
            )
        # The report's Source may spell its guide as either root's alias.
        guide_blob = _blob_at(root, original_head, canonical_ref(guide))
        if guide_blob is None:
            raise RoundCloseError(
                f"supersession/guide: {guide} is unavailable at {original_head}"
                f"; {next_step()}"
            )
        guide_text = guide_blob.decode("utf-8")
        if package != _resume_package_tuple(guide_text):
            raise RoundCloseError(
                f"continuation report differs from its guide package; {next_step()}"
            )
        bound = budget.limit_from_plan(guide_text)
        # A committed report is checked where it was first published, not against
        # future verifications. Drafts use HEAD, before any verifier can launch.
        for check in _head_texts(
            root, VERIFICATION_REPORT_PATTERNS, at=cutoff
        ).values():
            if any(
                canonical_ref(link) == canonical_ref(guide)
                for link in _report_guide_links(check)
            ):
                raise RoundCloseError(
                    "continuation follows an existing guide verification"
                    f"; {next_step()}"
                )
        history = _first_write(root, cutoff, ledger)
        grant_heads: dict[tuple[str, ...], str] = {}
        previous_rows: list[tuple[str, ...]] = []
        previous_grants: list[tuple[str, ...]] = []
        for commit, physical in history:
            snapshot = _read_git(
                root, "supersession/ledger-history", "show", f"{commit}:{physical}"
            )
            rows, amendments = budget._rows(snapshot), budget._amendments(snapshot)
            if (
                rows[: len(previous_rows)] != previous_rows
                or amendments[: len(previous_grants)] != previous_grants
            ):
                raise RoundCloseError(
                    f"continuation changes retained dispatch history; {next_step()}"
                )
            budget._effective_limit(snapshot, guide, "initial", bound)
            for grant in grants:
                if grant in amendments and grant not in grant_heads:
                    grant_heads[grant] = commit
                    if not budget._pending_implementation(snapshot, guide):
                        raise RoundCloseError(
                            "continuation grant is not for pending implementation"
                            f"; {next_step()}"
                        )
            previous_rows, previous_grants = rows, amendments
        if set(grant_heads) != set(grants):
            missing = [grant[10] for grant in grants if grant not in grant_heads]
            raise RoundCloseError(
                "continuation grant was not committed before publication: "
                + ", ".join(missing)
                + f"; {next_step()}"
            )
        for grant_head in grant_heads.values():
            for check in _head_texts(
                root, VERIFICATION_REPORT_PATTERNS, at=grant_head
            ).values():
                if any(
                    canonical_ref(link) == canonical_ref(guide)
                    for link in _report_guide_links(check)
                ):
                    raise RoundCloseError(
                        "continuation grant follows an existing guide verification"
                        f"; {next_step()}"
                    )
        results = [
            _require_sha(
                (_unquoted(_field(texts[item], RESULT_COMMIT_LABEL)) or ""),
                label="continuation result commit",
            )
            for item in (old, path)
        ]
        if results[0] == results[1]:
            raise RoundCloseError(
                f"continuation requires a distinct result commit; {next_step()}"
            )
        for grant_head in grant_heads.values():
            if grant_head in {original_head, results[1]}:
                raise RoundCloseError(
                    "continuation grants must be committed after the original report and before its result"
                    f"; {next_step()}"
                )
            for ancestor, descendant in (
                (original_head, grant_head),
                (grant_head, results[1]),
            ):
                _read_git(
                    root,
                    "supersession/continuation-ancestry",
                    "merge-base",
                    "--is-ancestor",
                    ancestor,
                    descendant,
                )
        for ancestor, descendant in ((results[0], results[1]), (results[1], cutoff)):
            _read_git(
                root,
                "supersession/continuation-ancestry",
                "merge-base",
                "--is-ancestor",
                ancestor,
                descendant,
            )
        result_ledgers = budget.cycle_ledgers(
            root, package["Parent cycle"], tree=results[1]
        )
        if len(result_ledgers) != 1:
            raise RoundCloseError(
                f"continuation result {results[1]} needs one live ledger; found {len(result_ledgers)}"
                f"; {next_step()}"
            )
        result_ledger = _read_git(
            root,
            "supersession/result-ledger",
            "show",
            f"{results[1]}:{result_ledgers[0]}",
        )
        result_rows = budget._rows(result_ledger)
        effective = budget._effective_limit(result_ledger, guide, "initial", bound)
        same = [row for row in result_rows if row[:2] == (guide, "initial")]
        cycles = [int(row[3]) for row in same]
        cycle_error = budget.replay_cycle_identities(
            result_ledger, guide, "initial", bound
        )
        cutoff_rows = budget._rows(cutoff_text)
        cutoff_grants = budget._amendments(cutoff_text)
        head_text = _read_git(
            root,
            "supersession/head-ledger",
            "show",
            f"{head}:{ledger}",
        )
        head_rows, head_grants = budget._rows(head_text), budget._amendments(head_text)
        if (
            head_rows[: len(cutoff_rows)] != cutoff_rows
            or head_grants[: len(cutoff_grants)] != cutoff_grants
        ):
            raise RoundCloseError(
                "continuation HEAD removes or changes cutoff ledger history"
                f"; {next_step()}"
            )
        if (
            any(grant not in budget._amendments(result_ledger) for grant in grants)
            or previous_rows[: len(result_rows)] != result_rows
            or not cycles
            or cycle_error is not None
            or int(grants[-1][2]) >= max(cycles)
            or max(cycles) > effective
        ):
            raise RoundCloseError(
                "continuation result lacks its bounded dispatch reservation: "
                + (
                    cycle_error
                    or "every committed grant must be used before the result"
                )
                + f"; {next_step()}"
            )
        return True
    except budget.InnerRedispatchError as error:
        detail, route = untail(error)
        raise RoundCloseError(
            f"progress/supersession: {detail}; {next_step(route)}"
        ) from error


def _same_attempt(
    old: str, path: str, texts: Mapping[str, str], *, root: Path | None = None
) -> None:
    """Refuse unless ``path`` restates ``old`` as the same attempt.

    A same-attempt replacement is a report revision, never new cost. It keeps
    the attempted cards, result commit, delivery round and Source tuple, or it
    is a `head_correction`: the same bytes with only its previous
    verification-chain head corrected — with ``root``, to the head
    `expected_previous_head` reads for ``old``'s attempt, as resume requires.
    A changed result needs the committed operator grant and bounded Git proof
    of `_continued_initial_attempt`; it never changes that attempt's identity.
    """

    def cards(report: str) -> set[str]:
        return {canonical_ref(ref) for ref in CARD_REF_ROW.findall(texts[report])}

    def result(report: str) -> str | None:
        return _field(texts[report], RESULT_COMMIT_LABEL)

    def source(report: str) -> list[str]:
        return [canonical_ref(ref) for ref in source_field(texts[report])]

    rounds = [DELIVERY_ROUND_FIELD.search(texts[report]) for report in (old, path)]
    if (
        root is not None
        and source(old) != source(path)
        and len(source(old)) == 2
        and head_correction(texts[old], texts[path])
    ):
        try:
            expected = expected_previous_head(
                root,
                guide=source_field(texts[old])[0],
                report=old,
            )
        except RoundCloseError as error:
            detail, route = step_route(str(error), None)
            raise RoundCloseError(
                f"progress/supersession: {path} corrects the head of {old}: {detail}"
                f"; {next_step(route)}"
            ) from error
        if canonical_ref(expected or "none") != source(path)[1]:
            raise RoundCloseError(
                f"progress/supersession: {path} corrects the previous head of "
                f"{old} to another than its guide's own, `{expected or 'none'}`"
                f"; {next_step()}"
            )
    old_identity, new_identity = (
        attempt_identity.report_identity(
            source(report),
            _visible_fields(texts[report], "Measurement repair supplement"),
            cards(report),
        )
        for report in (old, path)
    )
    if not attempt_identity.same_report_revision(
        old_identity,
        new_identity,
        results=(result(old), result(path)),
        rounds=(
            None if rounds[0] is None else rounds[0].groups(),
            None if rounds[1] is None else rounds[1].groups(),
        ),
        head_corrected=lambda: head_correction(texts[old], texts[path]),
        supplement_corrected=lambda: measurement_supplement_correction(
            texts[old], texts[path], old_path=old
        ),
        continued=None
        if root is None
        else lambda: _continued_initial_attempt(root, old, path, texts),
    ):
        raise RoundCloseError(
            f"progress/supersession: {path} changes the attempted cards, result commit or delivery round"
            f"; {next_step()}"
        )


def _attempt_successors(
    paths: Sequence[str], texts: Mapping[str, str], *, root: Path | None = None
) -> dict[str, str]:
    """Each explicitly replaced report of one attempt mapped to its replacement.

    Each replacement is the same attempt (`_same_attempt`), later than the
    report it replaces; one report has at most one replacement.
    """
    by_identity = {canonical_ref(path): path for path in paths}
    committed_reports = (
        _head_texts(root, IMPLEMENTATION_REPORT_PATTERNS, implementation_only=True)
        if root is not None
        else {}
    )
    successors: dict[str, str] = {}
    for path in paths:
        declared = (
            _committed_supersession(root, path, texts[path], committed_reports)
            if root is not None
            else superseded_report(texts[path], strict=True)
        )
        if declared is None:
            continue
        old = by_identity.get(canonical_ref(declared))
        if old is None or old == path or _stamp(old) >= _stamp(path):
            raise RoundCloseError(
                f"progress/supersession: {path} names an unavailable or non-earlier report"
                f"; {next_step()}"
            )
        if old in successors:
            raise RoundCloseError(
                f"progress/supersession: {old} has more than one superseding report"
                f"; {next_step()}"
            )
        _same_attempt(old, path, texts, root=root)
        successors[old] = path
    return successors


def _implementation_attempt_reports(
    paths: Sequence[str], texts: Mapping[str, str]
) -> list[str]:
    """One report per attempt: every replaced report dropped for its replacement."""
    replaced = _attempt_successors(paths, texts)
    return [path for path in paths if path not in replaced]


@dataclass(frozen=True)
class _ProgressChain:
    """The replan chain a guide belongs to: its reports, their order, its head.

    `rank` orders the reports, newest greatest: their place in the chain's links
    when those place every report in an order no two stamps contradict, else the
    file-name stamp they carry.
    """

    impl_reports: list[str]
    verify_reports: list[str]
    texts: dict[str, str]
    head: str | None
    head_unavailable: str | None
    rank: Mapping[str, tuple[int, str]]


def _unadmitted_writer_deviation_records(
    reports: Sequence[tuple[str, str]],
) -> list[dict[str, str]]:
    """Collect exact unadmitted-writer lines from committed report sections."""
    from tools import round_evidence

    records: list[dict[str, str]] = []
    for path, text in reports:
        section = report_preflight._section(
            report_preflight._visible(text), "## Deviations from plan"
        )
        records.extend(
            {
                "card": deviation["card"],
                "report": path,
                "deviation": deviation["line"],
            }
            for deviation in round_evidence.unadmitted_writer_deviations(
                "\n".join(section)
            )
        )
    return records


PACKAGE_IDENTITY = ("Goal doc", "First guide", "Parent cycle")
# A name is evidence of a role only when content is silent; the lookahead keeps
# a hyphen shared by adjacent tokens (`-impl-guide-verify-report-`).
LIFECYCLE_ROLE = re.compile(r"-(impl-guide|impl-report|verify-report)(?=-)")
MARKDOWN_PATH = re.compile(r"[^\s`|,;()]+\.md")
CARD_VERIFICATION = re.compile(r"^## Card verification\s*$", re.MULTILINE)
CARD_RESULTS = re.compile(r"^## Card results\s*$", re.MULTILINE)
HTML_COMMENT_SPAN = re.compile(r"<!--.*?-->", re.DOTALL)
NONE_VALUE = re.compile(r"`?none\b", re.IGNORECASE)


def _role(path: str) -> str | None:
    """The last role token in a file name, never a substring test."""
    roles = LIFECYCLE_ROLE.findall(path.rpartition("/")[2])
    return roles[-1] if roles else None


@lru_cache(maxsize=4096)
def _unfenced(text: str) -> str:
    """The text a reader is shown as content: fences and comments blanked."""
    text = HTML_COMMENT_SPAN.sub(lambda span: re.sub(r"[^\n]", " ", span[0]), text)
    lines: list[str] = []
    fence: str | None = None
    for line in text.split("\n"):
        stripped = line.strip()
        if fence is None and stripped[:3] in {"```", "~~~"}:
            fence = stripped[:3]
        elif fence is not None and stripped and set(stripped) == {fence[0]}:
            fence = None
        elif fence is None:
            lines.append(line)
            continue
        lines.append("")
    return "\n".join(lines)


@lru_cache(maxsize=4096)
def _first_fields(text: str) -> Mapping[str, str]:
    """Every visible bold field's first value, read in one pass."""
    fields: dict[str, str] = {}
    for match in FIELD_VALUE.finditer(_unfenced(text)):
        fields.setdefault(match.group("label").strip(), match.group("value").strip())
    return MappingProxyType(fields)


def _entries(value: str) -> list[str]:
    """A Source value's entries in order: backticked, else its comma-split items."""
    return list(source_entries(value))


def _source_tuples(text: str) -> Iterator[list[str]]:
    """The bold `**Source:**` tuple, then the Handoff `- Source:` tuple."""
    bold = _logical_field(_unfenced(text), "Source")
    if bold is not None:
        yield _entries(bold)
    lines = _unfenced(text).splitlines()
    handoff = _handoff_source(_section_body_lines(lines, HANDOFF_HEADING))
    if handoff is not None:
        yield _entries(handoff)


def _report_guide_links(text: str) -> list[str]:
    """Every explicit guide link a report carries, in order of precedence.

    The first entry of its Source tuples, then the templates' own `**Source
    guide:**` (implementation) and `**Impl guide:**` (verification) fields.
    """
    fields = _first_fields(text)
    return [
        *(named[0] for named in _source_tuples(text) if named),
        *_entries(fields.get("Source guide") or ""),
        *_entries(fields.get("Impl guide") or ""),
    ]


def _previous_head(text: str) -> LifecycleRef | None:
    """The previous verification-chain head a verification report names, if any."""
    value = _first_fields(text).get("Previous verification-chain head")
    if value is None:
        value = next(
            (named[2] for named in _source_tuples(text) if len(named) == 3), None
        )
    if value is None or NONE_VALUE.match(value.strip()):
        return None
    match = MARKDOWN_PATH.search(value)
    return canonical_ref(match[0]) if match else None


def _named_attempts(text: str) -> set[LifecycleRef]:
    """The implementation report a verification report names as its attempt."""
    values = [
        *(named[1] for named in _source_tuples(text) if len(named) == 3),
        *_entries(_first_fields(text).get("Implementation report") or ""),
    ]
    return {canonical_ref(value) for value in values}


def _source_corrections(reports: Mapping[str, str]) -> frozenset[str]:
    """The proven `Source reports` corrections among one guide's ``reports``.

    `round_close.py correct-source` writes one beside the verification it
    corrects, and the guard's `source_reports_restatement` proves it byte for
    byte. The original stays the attempt's chain link, whose `Source reports`
    resume reads from its correction, so a correction is never a chain tip
    (pragmatic v159 CR-02).
    """
    guard = report_preflight._guard()
    by_identity = {canonical_ref(path): path for path in reports}
    corrections: set[str] = set()
    for path, text in reports.items():
        old = by_identity.get(canonical_ref(superseded_report(text) or ""))
        if (
            old is not None
            and old != path
            and guard.source_reports_restatement(reports[old], text, old)
        ):
            corrections.add(canonical_ref(path))
    return frozenset(corrections)


def _source_correction(root: Path, path: str, text: str) -> str:
    """The committed `Source reports` correction of verification ``path``, else ``text``."""
    guard = report_preflight._guard()
    found = [
        candidate
        for name, candidate in _head_texts(root, VERIFICATION_REPORT_PATTERNS).items()
        if canonical_ref(name) != canonical_ref(path)
        and canonical_ref(superseded_report(candidate) or "") == canonical_ref(path)
        and guard.source_reports_restatement(text, candidate, path)
    ]
    if len(found) > 1:
        raise RoundCloseError(
            f"resume: {path} has more than one Source reports correction; {next_step()}"
        )
    return found[0] if found else text


def _retried_blocks(reports: Mapping[str, str]) -> frozenset[str]:
    """One guide's reports that are no chain tip of their own.

    A canonical `pre-admission-blocked-v1` report records no verdict, and
    `resume` never walks it as a chain link. A later verification naming the
    same attempt and the same previous head retries it, so the block is no
    second chain tip. A report with verdicts is never dropped: two of those
    still fork the chain. A proven `Source reports` correction of a verification
    is no tip of its own either (`_source_corrections`).
    """
    blocked = {
        path
        for path, text in reports.items()
        if selects_pre_admission_blocked_form(text)
        and not pre_admission_blocked_report_errors(
            text, require_missing_coordinate=False, require_receipt_call=False
        )
    }
    return frozenset(
        canonical_ref(path)
        for path in blocked
        if any(
            _stamp(other) > _stamp(path)
            and _named_attempts(text) & _named_attempts(reports[path])
            and _previous_head(text) == _previous_head(reports[path])
            for other, text in reports.items()
        )
    ) | _source_corrections(reports)


def _attempt_feed(text: str) -> str | None:
    """The head an implementation report was fed by: a path, `none`, or None if unsaid.

    Read like the post-stop scan reads it, with the reader-visible model: the
    standalone Source 2-tuple, else the Summary's previous-head field.
    """
    value: str | None = None
    for source in report_preflight.standalone_sources(text):
        # A guide-and-head Source: its feedback is the one previous head.
        feedback = attempt_identity.report_identity(_entries(source), None, ()).feedback
        if isinstance(feedback, tuple) and len(feedback) == 1:
            value = feedback[0]
            break
    if value is None:
        value = next(
            iter(_visible_fields(text, "Previous verification-chain head")), None
        )
    if value is None:
        return None
    if NONE_VALUE.match(value.strip()):
        return "none"
    match = MARKDOWN_PATH.search(value)
    return canonical_ref(match[0]) if match else None


def _package_identity(text: str) -> dict[str, str]:
    fields = _first_fields(text)
    values = {label: _unquoted(fields.get(label)) for label in PACKAGE_IDENTITY}
    return {label: canonical_ref(value) for label, value in values.items() if value}


def _other_package(first: Mapping[str, str], second: Mapping[str, str]) -> bool:
    """Two artifacts declare different Goal packages: a shared field differs."""
    return any(second.get(label, value) != value for label, value in first.items())


def _progress_chain(root: Path, guide: str, text: str) -> _ProgressChain:
    """Select a chain's reports by their explicit links, never by file name.

    A guide is a file carrying a `### IMPL-nn:` card heading; a report belongs to
    the guide its own Source names first. A guide whose `**Source:**` is exactly
    one verification report continues that report's guide (a target-IV replan,
    as `resume` reads it), followed both ways, so every guide of the chain reads
    the same head and rounds. Reports declaring another Goal package are not the
    chain's, and a chain that forks, conflicts or cannot be resolved is
    unavailable rather than the newest file.
    """
    tracked = _tracked(root, "docs/impl-guides/*.md", "docs/plumbrule/impl-guides/*.md")
    texts = _report_texts(root, tracked)
    by_identity = {canonical_ref(path): path for path in tracked}
    guides = {
        identity: path
        for identity, path in by_identity.items()
        if CARD_HEADING.search(_unfenced(texts[path]))
    }
    guides.setdefault(canonical_ref(guide), guide)

    def kind(path: str) -> str | None:
        if canonical_ref(path) in guides:
            return "guide"
        visible = _unfenced(texts[path])
        if CARD_VERIFICATION.search(visible):
            return "verify-report"
        if CARD_RESULTS.search(visible):
            return "impl-report"
        role = _role(path)
        return role if role in {"impl-report", "verify-report"} else None

    kinds = {canonical_ref(path): kind(path) for path in tracked}
    reports = [path for path in tracked if kinds[canonical_ref(path)] is not None]
    reports = [path for path in reports if kinds[canonical_ref(path)] != "guide"]

    def linked(path: str) -> LifecycleRef | None:
        for link in _report_guide_links(texts[path]):
            if canonical_ref(link.partition("#")[0]) in guides:
                return canonical_ref(link.partition("#")[0])
        return None

    identity = _package_identity(text)
    by_guide: dict[str, list[str]] = {}
    foreign: dict[str, list[str]] = {}
    for path in reports:
        owner = linked(path)
        if owner is None:
            continue
        conflict = _other_package(identity, _package_identity(texts[path]))
        (foreign if conflict else by_guide).setdefault(owner, []).append(path)

    def verifications(segment: str) -> list[str]:
        return [
            path
            for path in by_guide.get(segment, [])
            if kinds[canonical_ref(path)] == "verify-report"
        ]

    def heads(segment: str) -> list[str]:
        own = verifications(segment)
        retried = _retried_blocks({path: texts[path] for path in own})
        own = [path for path in own if canonical_ref(path) not in retried]
        named = {_previous_head(texts[path]) for path in own}
        return sorted(
            (path for path in own if canonical_ref(path) not in named), key=_stamp
        )

    def replan_source(guide_text: str) -> str | None:
        sources = source_field(_unfenced(guide_text))
        source = sources[0].partition("#")[0] if len(sources) == 1 else ""
        if kinds.get(canonical_ref(source)) == "verify-report":
            return by_identity[canonical_ref(source)]
        return None

    def guide_text(identity_ref: LifecycleRef) -> str:
        return (
            text
            if identity_ref == canonical_ref(guide)
            else texts[guides[identity_ref]]
        )

    def walk(segment: str, tip: str | None) -> list[str]:
        """A guide's verification chain walked back from `tip`, newest first."""
        own = {canonical_ref(path): path for path in verifications(segment)}
        kept: list[str] = []
        current = canonical_ref(tip) if tip else None
        while current in own and own[current] not in kept:
            kept.append(own[current])
            current = _previous_head(texts[own[current]])
        return kept

    def placed(
        index: int, tip: str | None, source: str | None
    ) -> dict[str, tuple[int, int, int] | None]:
        """Each of one guide's reports placed by its own links, None where they cannot.

        Its verification chain walked back from `tip` orders the verifications;
        each places the attempt it names just before itself, and an attempt none
        names follows the head that fed it (`none`, or the replan `source`, first).
        One fed by a verification off the walk is placed after all of it.
        """
        segment = segments[index]
        chain = walk(segment, tip)[::-1]
        step = {canonical_ref(check): number for number, check in enumerate(chain)}
        own = {canonical_ref(path) for path in verifications(segment)}
        first = {"none", canonical_ref(source or "none")}
        keys: dict[str, tuple[int, int, int] | None] = {
            check: (index, number, 1) for number, check in enumerate(chain)
        }
        for path in by_guide.get(segment, []):
            if kinds[canonical_ref(path)] != "impl-report":
                continue
            named = [
                number
                for number, check in enumerate(chain)
                if canonical_ref(path) in _named_attempts(texts[check])
            ]
            feed = _attempt_feed(texts[path])
            if named:
                number = named[0]
            elif feed in first:
                number = 0
            elif feed in step:
                number = step[canonical_ref(feed)] + 1
            elif feed in own:
                number = len(chain)
            else:
                keys[path] = None
                continue
            keys[path] = (index, number, 0)
        return keys

    def up_to(
        segment: str,
        source: str | None,
        keys: Mapping[str, tuple[int, int, int] | None],
    ) -> list[str]:
        """An earlier guide's reports up to the replan source, as resume walks it.

        Two stamped names compare by their stamps; a name without one is kept
        when its links place it before the source. A report no link places keeps
        the stamp comparison, which keeps every name without a stamp.
        """
        kept = walk(segment, source)
        end = _stamp(source) if kept and source else ""

        def precedes(path: str) -> bool:
            key = keys.get(path)
            if key is None or (end and _stamp(path)):
                return _stamp(path) <= end
            return key[1] < len(kept)

        return kept + [
            path
            for path in by_guide.get(segment, [])
            if kinds[canonical_ref(path)] == "impl-report" and precedes(path)
        ]

    def dangling_source(guide_text: str) -> str | None:
        """A single Source that names a verification report nothing tracks."""
        sources = source_field(_unfenced(guide_text))
        source = sources[0].partition("#")[0] if len(sources) == 1 else ""
        if (
            _role(source) == "verify-report"
            and canonical_ref(source).startswith("docs/impl-guides/")
            and canonical_ref(source) not in kinds
        ):
            return source
        return None

    unavailable: list[str] = []
    segments = [canonical_ref(guide)]
    if (missing := dangling_source(text)) is not None:
        unavailable.append(
            f"replan source `{missing}` of `{segments[0]}` is not a tracked "
            "verification report"
        )
    # Back: a replan guide names its predecessor's head as its only Source.
    while (source := replan_source(guide_text(segments[0]))) is not None:
        predecessor = linked(source)
        if predecessor is None or predecessor in segments:
            unavailable.append(
                f"replan source `{source}` of `{segments[0]}` does not link to "
                "another tracked guide"
            )
            break
        if _other_package(identity, _package_identity(guide_text(predecessor))):
            unavailable.append(
                f"replan source `{source}` belongs to another Goal package"
            )
            break
        segments.insert(0, predecessor)
    # Forward: a committed replan guide whose only Source is this chain's head.
    successors: dict[str, list[LifecycleRef]] = {}
    for identity_ref in guides:
        if (source := replan_source(guide_text(identity_ref))) is not None:
            successors.setdefault(canonical_ref(source), []).append(identity_ref)
    while len(tips := heads(segments[-1])) == 1:
        following = [
            path
            for path in successors.get(canonical_ref(tips[0]), [])
            if path not in segments
        ]
        if len(following) != 1 or _other_package(
            identity, _package_identity(guide_text(following[0]))
        ):
            break
        segments.append(following[0])
    branches = [
        path
        for segment in segments
        for report in verifications(segment)
        for path in successors.get(canonical_ref(report), [])
        if path not in segments
    ]
    if branches:
        unavailable.append(
            "the chain forks into replan guides outside it: "
            + ", ".join(f"`{guides[path]}`" for path in branches)
        )
    for earlier, later in zip(segments, segments[1:], strict=False):
        source = replan_source(guide_text(later))
        if [canonical_ref(path) for path in heads(earlier)] != [
            canonical_ref(source or "")
        ]:
            unavailable.append(
                f"the verification chain of `{earlier}` does not end at the replan "
                f"source `{source}`"
            )
    claimed = [path for segment in segments for path in foreign.get(segment, [])]
    if claimed:
        unavailable.append(
            ", ".join(f"`{path}`" for path in claimed)
            + " names a guide of this chain under another Goal package"
        )
    own = verifications(segments[-1])
    tips = heads(segments[-1])
    if len(tips) > 1:
        unavailable.append(
            "the verification chain forks: " + ", ".join(f"`{path}`" for path in tips)
        )
    elif own and not tips:
        unavailable.append("no verification report of this guide ends its chain")
    # The summary reads the newest report, so the order comes from the links the
    # reports carry, never their names: an admitted report need not carry a
    # stamp. A chain whose links do not place every report, or place two stamped
    # names against their stamps, keeps its names' stamp order as it had before
    # those links were read; its verifications still follow their own walk.
    sources = [None, *(replan_source(guide_text(later)) for later in segments[1:])]
    ends = [*sources[1:], tips[0] if len(tips) == 1 else None]
    keys = {
        path: key
        for index, (end, source) in enumerate(zip(ends, sources, strict=True))
        for path, key in placed(index, end, source).items()
    }
    members = [
        path
        for index, segment in enumerate(segments)
        for path in (
            up_to(segment, ends[index], keys)
            if index + 1 < len(segments)
            else by_guide.get(segment, [])
        )
    ]
    places = {path: key for path in members if (key := keys.get(path)) is not None}
    ordered = sorted(places, key=lambda path: (*places[path], _stamp(path)))

    def agrees(order: list[str]) -> bool:
        stamps = [_stamp(path) for path in order if _stamp(path)]
        return stamps == sorted(stamps)

    rank: dict[str, tuple[int, str]] = (
        {path: (number, "") for number, path in enumerate(ordered)}
        if len(ordered) == len(members) and agrees(ordered)
        else {path: (0, _stamp(path)) for path in members}
    )
    checks = [path for path in members if kinds[canonical_ref(path)] == "verify-report"]
    walked = [path for path in ordered if kinds[canonical_ref(path)] == "verify-report"]
    # A name is never a link, but a report named after a chain guide that links
    # nowhere is data missing from the chain, not a report to leave out quietly.
    stems = tuple(
        segment.rpartition("/")[2].removesuffix(".md") + "-" for segment in segments
    )
    unlinked = [
        path
        for path in reports
        if path.rpartition("/")[2].startswith(stems)
        and not any(
            link.partition("#")[0].endswith(".md")
            for link in _report_guide_links(texts[path])
        )
    ]
    if unlinked:
        unavailable.append(
            ", ".join(f"`{path}`" for path in unlinked)
            + " is named after a guide of this chain but links to no guide"
        )
    source = replan_source(guide_text(segments[-1]))
    head = tips[0] if len(tips) == 1 else None if own else source
    return _ProgressChain(
        impl_reports=sorted(
            (path for path in members if kinds[canonical_ref(path)] == "impl-report"),
            key=rank.__getitem__,
        ),
        verify_reports=walked
        if len(walked) == len(checks) and agrees(walked)
        else sorted(checks, key=rank.__getitem__),
        texts={path: texts[path] for path in members},
        head=None if unavailable else head,
        head_unavailable="unavailable — " + "; ".join(unavailable)
        if unavailable
        else None,
        rank=MappingProxyType(rank),
    )


def render_progress(root: Path, guide: str) -> dict[str, Any]:
    """Render the three-part progress display from committed artifacts alone."""

    with _scoped_guard_outputs(root):
        return _render_progress_body(root, guide)


def _render_progress_body(root: Path, guide: str) -> dict[str, Any]:

    root = root.resolve()
    guide = artifact_file(root, guide).relative_to(root).as_posix()
    text = lifecycle_paths.read_artifact(
        root, lifecycle_paths.physical_path(root, guide), encoding="utf-8"
    )
    first_guide = _unquoted(_field(text, "First guide"))
    chain_root = first_guide or guide
    chain_root_stem = Path(chain_root).stem
    goal_doc = _unquoted(_field(text, "Goal doc"))
    parent_cycle = _unquoted(_field(text, "Parent cycle"))
    try:
        version = (TOOLKIT_ROOT / "version.txt").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        version = "unavailable"
    head = git(root, "progress/head", "rev-parse", "HEAD")
    branch = git(root, "progress/branch", "rev-parse", "--abbrev-ref", "HEAD")
    dirty = (
        "dirty" if git(root, "progress/status", "status", "--porcelain") else "clean"
    )

    chain = _progress_chain(root, guide, text)
    impl_reports, verify_reports = chain.impl_reports, chain.verify_reports
    texts = chain.texts
    successors = _attempt_successors(impl_reports, texts, root=root)
    impl_reports = [path for path in impl_reports if path not in successors]
    chain_head = chain.head

    cards = CARD_HEADING.findall(text)
    waves: dict[str, int | None] = {}
    for match in CARD_BLOCK.finditer(text):
        wave = WAVE_FIELD.search(match.group(0))
        waves[match.group(1)] = int(wave.group(1)) if wave is not None else None
    states = guard_card_states(root, guide)
    verified = [card for card in cards if states.get(card, ("",) * 3)[0] == "verified"]
    # The guard's own `Attempted` column: a card an implementation report named,
    # never a verification row that merely abstained on it.
    attempted = {
        card
        for card in cards
        if states.get(card, ("", "", ""))[1] not in {"", "—", "none", "not attempted"}
    }
    newest_impl = impl_reports[-1] if impl_reports else None
    newest_report = max(
        [*impl_reports, *verify_reports], key=chain.rank.__getitem__, default=None
    )

    rows: list[ProgressRow] = []
    rows.append(
        ProgressRow(
            "plan", chain_root_stem, len(verified), len(cards), "finding_guard.py cards"
        )
    )
    numbered = {card: wave for card, wave in waves.items() if wave is not None}
    if not numbered:
        rows.append(
            ProgressRow(
                "wave / stage",
                "—",
                None,
                None,
                "card `**Wave:**` field",
                "unavailable — no card in this guide records a wave",
            )
        )
        current_wave: int | None = None
        last_wave: int | None = None
    else:
        last_wave = max(numbered.values())
        unclosed = [wave for card, wave in numbered.items() if card not in verified]
        current_wave = min(unclosed) if unclosed else last_wave
        in_wave = [card for card, wave in numbered.items() if wave == current_wave]
        closed_in_wave = [card for card in in_wave if card in verified]
        left_out = len(waves) - len(numbered)
        rows.append(
            ProgressRow(
                "wave / stage",
                f"{current_wave} of {last_wave}",
                len(closed_in_wave),
                len(in_wave),
                "card `**Wave:**` field",
                "—" if not left_out else f"{left_out} card(s) record no wave",
            )
        )
    report_rounds: dict[str, int] = {}
    completed: set[str] = set()
    replacement = {canonical_ref(old): new for old, new in successors.items()}
    for check in verify_reports:
        linked = set(_named_attempts(texts[check]))
        # A verification names the attempt; a replacement stands for it.
        while linked & set(replacement):
            linked = {canonical_ref(replacement.get(ref, ref)) for ref in linked}
        number = DELIVERY_ROUND_FIELD.search(texts[check])
        for report in impl_reports:
            if canonical_ref(report) in linked:
                completed.add(report)
                if number:
                    report_rounds[report] = int(number[1])
    for index, report in enumerate(impl_reports, 1):
        number = DELIVERY_ROUND_FIELD.search(texts[report])
        report_rounds.setdefault(report, int(number[1]) if number else index)
    verified_rounds = len(completed)
    round_field = (
        DELIVERY_ROUND_FIELD.search(texts[newest_report]) if newest_report else None
    )
    # OP-32: inside a Goal package the count is against the Goal's own bound, read
    # as `resume` reads it; the phase machine's 5 stays for a guide outside one.
    goal_bound: int | None = None
    if goal_doc is not None:
        try:
            goal_file: Path | None = artifact_file(root, goal_doc)
        except RoundCloseError:
            goal_file = None
        goal_text = (
            lifecycle_paths.read_artifact(
                root,
                lifecycle_paths.physical_path(root, goal_doc),
                encoding="utf-8",
            )
            if goal_file is not None
            else None
        )
        bound_value = (
            _package_field(goal_text, "Round bound") if goal_text is not None else None
        )
        if bound_value is not None and bound_value.isdecimal() and int(bound_value):
            goal_bound = int(bound_value)
    bound = goal_bound or 5
    if round_field is not None:
        position = f"{round_field.group(1)} of {round_field.group(2)}"
        read_from = "`**Delivery round:**` field of the newest report"
    else:
        position = f"{len(impl_reports)} of {bound} (counted)"
        read_from = (
            "chain implementation reports counted against the Goal's "
            f"`**Round bound:**` of {bound}"
            if goal_bound
            else "chain implementation reports counted against the bound of 5"
        )
    # A chain that cannot be resolved has no round count: its survivors are a
    # partial set, never the budget position.
    gap = chain.head_unavailable
    rows.append(
        ProgressRow("repair round", "—", None, None, read_from, gap)
        if gap
        else ProgressRow(
            "repair round", position, verified_rounds, len(impl_reports), read_from
        )
    )
    if goal_doc is None:
        rows.append(
            ProgressRow(
                "outcome round",
                "—",
                None,
                None,
                "goal doc `**Source reports:**`",
                "unavailable — this guide is outside a Goal package",
            )
        )
    elif chain.head_unavailable is not None:
        rows.append(
            ProgressRow(
                "outcome round",
                "—",
                None,
                None,
                "goal doc `**Source reports:**` ∪ outcome `**Closing report:**`",
                f"chain head {chain.head_unavailable}",
            )
        )
    else:
        goal_text = lifecycle_paths.read_artifact(
            root,
            lifecycle_paths.physical_path(root, goal_doc),
            encoding="utf-8",
        )
        roots = source_field(goal_text, "Source reports")
        outcomes = _tracked(
            root,
            "docs/audits/outcome-review-*.md",
            "docs/plumbrule/audits/outcome-review-*.md",
        )
        measured = 0
        for source in roots:
            for outcome in outcomes:
                outcome_text = lifecycle_paths.read_artifact(
                    root,
                    lifecycle_paths.physical_path(root, outcome),
                    encoding="utf-8",
                )
                if canonical_ref(
                    _unquoted(_field(outcome_text, "Source report")) or ""
                ) == canonical_ref(source) and (
                    chain_head is not None
                    and canonical_ref(
                        _unquoted(_field(outcome_text, "Closing report")) or ""
                    )
                    == canonical_ref(chain_head)
                ):
                    measured += 1
                    break
        rows.append(
            ProgressRow(
                "outcome round",
                Path(chain_head).stem if chain_head else "none",
                measured,
                len(roots),
                "goal doc `**Source reports:**` ∪ outcome `**Closing report:**`",
            )
        )
    rows.append(
        ProgressRow(
            "cards",
            Path(newest_report).stem if newest_report else "—",
            len(attempted),
            len(cards),
            "`## Card results` ∪ `## Card verification`",
        )
    )
    opened = _open_refs_or_empty(root)
    rows.append(
        ProgressRow(
            "open — repository", str(root), len(opened), None, "finding_guard.py open"
        )
    )
    if parent_cycle is None:
        rows.append(
            ProgressRow(
                "open — this cycle",
                "—",
                None,
                None,
                "source rows ∩ `finding_guard.py open`",
                "unavailable — this guide is outside a Review Cycle",
            )
        )
    else:
        in_cycle = cycle_membership(
            root,
            frozenset(
                canonical_ref(ref).rpartition("#")[0] for ref in REF_TOKEN.findall(text)
            ),
            parent_cycle,
        )
        cycle_open = [ref for ref in opened if in_cycle(ref)]
        ever = {ref for ref in [*opened, *_closed_refs(root)] if in_cycle(ref)}
        rows.append(
            ProgressRow(
                "open — this cycle",
                Path(parent_cycle).stem,
                len(cycle_open),
                len(ever),
                "source rows plus IV/EFF with the exact Parent cycle ∩ `finding_guard.py open`",
            )
        )
    taken = (
        len(
            {
                ref
                for ref in CARD_REF_ROW.findall(texts[newest_impl])
                if canonical_ref(ref).startswith(f"{canonical_ref(guide)}#")
            }
        )
        if newest_impl
        else 0
    )
    rows.append(
        ProgressRow(
            "taken this round",
            Path(newest_impl).stem if newest_impl else "—",
            taken,
            len(cards),
            "newest report's own `## Card results`",
        )
    )
    rows.append(
        ProgressRow(
            "closed this cycle",
            Path(chain_head).stem if chain_head else "—",
            len(verified),
            len(cards),
            "cumulative `verified` union",
        )
    )
    rows.append(
        ProgressRow(
            "added this cycle",
            "—",
            None,
            None,
            "`entered(n)` since the First guide",
            "unavailable — exact entered(n) history lives in the iteration ledger's "
            "retained snapshots, not in the committed reports this renderer reads",
        )
    )
    running = (
        1 if newest_impl is not None and verified_rounds < len(impl_reports) else 0
    )
    rows.append(
        ProgressRow(
            "rounds",
            "—",
            None,
            None,
            "delivery-round identity ∪ decision register",
            gap,
        )
        if gap
        else ProgressRow(
            "rounds",
            f"{verified_rounds} done / {running} running / unavailable planned",
            verified_rounds,
            None,
            "delivery-round identity ∪ decision register",
            "planned is unavailable — the decision register encodes no machine-derived "
            "pending count",
        )
    )

    implementer = (
        _field(texts[newest_impl], "Runtime and workspace mode")
        if newest_impl
        else None
    ) or "unavailable — no implementation report yet"
    implementation_stats = [
        f"{Path(report).stem}: {_field(texts[report], 'Reasoning tier applied')}"
        for report in impl_reports
        if _field(texts[report], "Reasoning tier applied")
    ]
    other_stats = [
        f"{Path(report).stem}: {_field(texts[report], 'Reasoning tier applied')}"
        for report in verify_reports
        if _field(texts[report], "Reasoning tier applied")
    ]
    unadmitted_writer = _unadmitted_writer_deviation_records(
        [(report, texts[report]) for report in impl_reports]
    )
    measured_outcomes: dict[str, str] = {}
    for report in verify_reports:
        artifact, _ = report_preflight._guard()._artifact_from_text(
            report, texts[report]
        )
        for ref, outcome in artifact.verifications.items():
            if (
                canonical_ref(ref).startswith(f"{canonical_ref(guide)}#")
                and outcome != "not checked"
            ):
                measured_outcomes[ref.rpartition("#")[2]] = outcome
    tallies: dict[str, int] = {}
    for card in cards:
        outcome = measured_outcomes.get(
            card, "awaiting verification" if card in attempted else "not attempted"
        )
        tallies[outcome] = tallies.get(outcome, 0) + 1
    tally = ", ".join(f"{name} {count}" for name, count in sorted(tallies.items()))
    open_iv = sum(1 for ref in opened if "#IV-" in ref)
    open_eff = sum(1 for ref in opened if "#EFF-" in ref)
    wave_words = (
        f"wave {current_wave} of {last_wave}, "
        if current_wave is not None and last_wave is not None
        else ""
    )
    eli5 = (
        f"**ELI5:** {wave_words}{len(verified)} of {len(cards)} cards independently "
        f"verified; {len(attempted)} attempted; "
        + (
            "round state unavailable"
            if gap
            else "a verification is owed"
            if running
            else "no round is running"
        )
    )
    lines = [
        f"# Progress — {chain_root_stem}",
        "",
        eli5,
        f"**Toolkit version:** {version}",
        f"**Read at:** {head} — branch {branch}, worktree {dirty}",
        f"**Guide:** `{guide}`",
        f"**Chain root:** `{chain_root}`",
        "**Chain head:** "
        + (chain.head_unavailable or (f"`{chain_head}`" if chain_head else "none")),
        "**Card source:** finding_guard.py cards",
        f"**Delegated implementer:** {implementer}",
        "**Implementation-agent stats:** "
        + (
            "; ".join(implementation_stats) if implementation_stats else "none recorded"
        ),
        "**Other-agent stats:** "
        + ("; ".join(other_stats) if other_stats else "none recorded"),
        *(
            [
                "",
                "**Unadmitted writer:** "
                + "; ".join(item["deviation"] for item in unadmitted_writer),
            ]
            if unadmitted_writer
            else []
        ),
        "",
        PROGRESS_TABLE_HEADER,
        *(_row(row.cells(), step="progress/row") for row in rows),
        "",
        "Rounds detail: "
        + (
            gap
            or "; ".join(
                f"round {report_rounds[report]}: "
                + ("done" if report in completed else "running")
                + f" — {Path(report).stem}"
                for index, report in enumerate(impl_reports, 1)
            )
            or "none"
        ),
        f"Card outcomes: {tally}. Open IV: {open_iv}. Open EFF: {open_eff}.",
    ]
    display = "\n".join(lines) + "\n"
    if [row.level for row in rows] != list(PROGRESS_LEVELS):
        raise RoundCloseError(
            f"progress/rows: the eleven rows are not in order; {next_step()}"
        )
    return {
        "schema": "round-close-progress-v1",
        "guide": guide,
        "read_at": head,
        "unadmitted_writer": unadmitted_writer,
        "eli5": eli5,
        "outcomes": tallies,
        "attempted": len(attempted),
        "verified": len(verified),
        "completed_current_rounds": None if gap else verified_rounds,
        "spent_rounds": None
        if gap
        else int(round_field[1])
        if round_field
        else len(impl_reports),
        "round_bound": None if gap else int(round_field[2]) if round_field else bound,
        "next_attempt": None
        if gap
        else (
            int(round_field[1]) + 1
            if int(round_field[1]) < int(round_field[2])
            else None
        )
        if round_field
        else len(impl_reports) + 1,
        "open_counts": {
            prefix: sum(f"#{prefix}-" in ref for ref in opened)
            for prefix in ("OP", "IV", "EFF")
        },
        "rows": [
            dict(
                zip(
                    ("level", "position", "done", "of", "%", "read_from", "reason"),
                    row.cells(),
                    strict=True,
                )
            )
            for row in rows
        ],
        "display": display,
    }


#: A report-kit/report-route runtime. `antigravity` resolves as `claude-code` does
#: and translates the pair once against `--agy-models` (`tools/agy_models.py`).
PROTECTED_RUNTIME_CHOICES = ("claude-code", "codex", "antigravity")
AGY_MODELS_HELP = "a saved `agy models` listing; required with --runtime antigravity"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)

    wave = commands.add_parser("integrate")
    wave.add_argument("--root", type=Path, default=Path.cwd())
    wave.add_argument("--base", required=True)
    wave.add_argument("--writer", action="append", dest="writers", default=[])
    wave.add_argument("--integration-path", action="append", default=[], metavar="PATH")
    wave.add_argument("--message-file", type=Path)
    wave.add_argument("--capture-base")
    wave.add_argument("--capture-output", type=Path)
    wave.add_argument(
        "--capture-owner",
        "--integration-owner",
        dest="capture_owner",
        default=INTEGRATION_CAPTURE_OWNER,
        help="owner of the wave's integration capture; one owner per collection",
    )
    wave.add_argument(
        "--wave",
        type=int,
        help="the wave being integrated; its default capture owner is "
        "orchestrator:integration-w{N}",
    )

    kit = commands.add_parser(
        "report-kit",
        help="generate the single report author's brief and launch script",
    )
    kit.add_argument("--root", type=Path, default=Path.cwd())
    kit.add_argument("--guide", type=Path, required=True)
    kit.add_argument(
        "--run-dir", type=Path, action="append", dest="run_dirs", required=True
    )
    kit.add_argument(
        "--collection", type=Path, action="append", dest="collections", required=True
    )
    kit.add_argument("--output-dir", type=Path, required=True)
    kit.add_argument("--runtime", choices=PROTECTED_RUNTIME_CHOICES, required=True)
    kit.add_argument("--agy-models", type=Path, help=AGY_MODELS_HELP)
    kit.add_argument("--catalogue", type=Path)
    kit.add_argument("--claude-probes", type=Path)
    kit.add_argument(
        "--report",
        type=Path,
        help="the single report author's draft and its card outcomes",
    )

    route = commands.add_parser(
        "report-route", help="resolve the drafter or final signer before launch"
    )
    route.add_argument("--role", choices=implementation_authorship.ROLES, required=True)
    route.add_argument("--runtime", choices=PROTECTED_RUNTIME_CHOICES, required=True)
    route.add_argument("--agy-models", type=Path, help=AGY_MODELS_HELP)
    route.add_argument("--catalogue", type=Path)
    route.add_argument("--claude-probes", type=Path)
    route.add_argument(
        "--report",
        type=Path,
        help="the signer's draft: its own card outcomes may admit the single-author class",
    )
    author = commands.add_parser(
        "report-author",
        help="emit the report's authorship JSON; signer runs mechanical admission",
    )
    author.add_argument(
        "--role", choices=implementation_authorship.ROLES, required=True
    )
    author.add_argument("--resolution", type=Path, required=True)
    author.add_argument("--native", type=Path, required=True)
    author.add_argument("--root", type=Path, default=Path.cwd())
    author.add_argument("--draft", type=Path)
    author.add_argument("--artifact-path")
    author.add_argument(
        "--decisions",
        type=Path,
        help="signer's JSON: signer_run_id, report_sha256, exact card_outcomes map",
    )
    author.add_argument(
        "--required-readings",
        type=Path,
        help="signer's readings JSON list, checked against the draft before signing",
    )

    rendered = commands.add_parser("report")
    rendered.add_argument("--root", type=Path, default=Path.cwd())
    rendered.add_argument(
        "--guide", type=Path, help="required for v1 implementation facts"
    )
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

    draft = commands.add_parser(
        "draft",
        help="render mechanical-report-v1 facts to stdout; no writes or review launch",
    )
    draft.add_argument("--root", type=Path, default=Path.cwd())
    draft.add_argument("--facts", type=Path, required=True)
    draft.add_argument(
        "--artifact-path",
        required=True,
        help="intended repository-relative report path",
    )
    receipt = commands.add_parser(
        "cost-receipt",
        help=(
            "print an authored draft with its runtime-cost-receipt-v1 embedded "
            "before Handoff; no writes"
        ),
    )
    receipt.add_argument("--draft", type=Path, required=True)
    receipt.add_argument("--artifact-path", required=True)
    receipt.add_argument(
        "--cost",
        type=Path,
        required=True,
        help="runtime inputs: artifact_commit, events, local and optional native",
    )
    envelope = commands.add_parser(
        "admission-envelope",
        help="print a draft with its one machine envelope rendered from its existing native admission; no writes",
    )
    envelope.add_argument("--root", type=Path)
    envelope.add_argument("--draft", type=Path, required=True)
    envelope.add_argument("--admission", type=Path, required=True)
    preflight = commands.add_parser(
        "preflight",
        help="check editable report bytes before requesting semantic review",
    )
    preflight.add_argument("--root", type=Path, default=Path.cwd())
    preflight.add_argument("--draft", type=Path, required=True)
    preflight.add_argument("--artifact-path", required=True)
    preflight.add_argument("--role", choices=report_preflight.ROLES, required=True)
    preflight.add_argument(
        "--source-report",
        action="append",
        dest="source_reports",
        help="authoritative current root; repeat in source order for verification",
    )

    preflight.add_argument(
        "--require-cost-receipt",
        action="store_true",
        help="refuse a draft without its receipt: the reply will be the compact projection",
    )
    preflight.add_argument(
        "--before-verifier",
        type=Path,
        help="check exact writer receipts and required readings before independent verification",
    )
    preflight.add_argument(
        "--required-readings",
        type=Path,
        help="draft-time check of the readings JSON list --before-verifier takes; "
        "needs no admitted head or collection",
    )
    preflight.add_argument(
        "--staged-gate",
        action="store_true",
        help="also run the staged role gate the publication commit runs, on this "
        "draft staged in a disposable clone of --root at HEAD",
    )
    package = commands.add_parser(
        "package-preflight",
        help="admit editable Goal/guide/parent package before freezing or launch",
    )
    package.add_argument("--root", type=Path)
    package.add_argument("--facts", type=Path, required=True)
    package.add_argument("--ledger", type=Path)
    package.add_argument("--stages", type=Path)

    opening = commands.add_parser(
        "ledger-init",
        help=(
            "create and stage a new cycle's live ledger, stage table and O(0) once, "
            "after the full package check; never commits"
        ),
    )
    opening.add_argument("--root", type=Path, required=True)
    opening.add_argument("--facts", type=Path, required=True)
    opening.add_argument(
        "--cost-predecessor",
        help="<ledger path>@<full sha> whose spent rounds a metadata successor keeps",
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
    observation.add_argument(
        "--progress",
        help="the rendered `**ELI5:**` status line; exclusive with --progress-render",
    )
    observation.add_argument(
        "--progress-render",
        action="store_true",
        help=(
            "derive the `**ELI5:**` line from `progress` over the observed guide "
            "instead of passing it in; the whole display is returned as progress_display"
        ),
    )
    observation.add_argument(
        "--guide-path",
        help="repository-relative guide the progress render reads; defaults to --guide",
    )
    observation.add_argument("--gate", required=True)
    observation.add_argument("--terminator", required=True)
    observation.add_argument(
        "--demote",
        action="append",
        default=[],
        help="an IV an earlier row named that replays held below the package floor",
    )
    observation.add_argument("--demote-reason", default="")
    observation.add_argument(
        "--outcome",
        action="append",
        default=[],
        help="exact committed closing report, in queue order",
    )
    observation.add_argument(
        "--outcome-accounting",
        type=Path,
        help="provenance-bound entering-ref accounting JSON",
    )
    observation.add_argument(
        "--previous",
        type=Path,
        help=(
            "the predecessor observation's retained refs snapshot; every iteration "
            "but 0 must name one, and its absence is refused rather than written "
            "into the ledger as a first observation"
        ),
    )

    observation_fix = commands.add_parser(
        "correct-observation",
        help="append an original-state-proven target-metadata correction; never a new observation",
    )
    observation_fix.add_argument("--root", type=Path, default=Path.cwd())
    observation_fix.add_argument("--ledger", type=Path, required=True)
    observation_fix.add_argument("--guide", required=True)
    observation_fix.add_argument("--verification", required=True)
    observation_fix.add_argument("--iter", type=int, required=True)
    observation_fix.add_argument("--redundant-iter", type=int)
    observation_fix.add_argument("--reason", required=True)
    observation_fix.add_argument(
        "--native", type=Path, help="original native operator session record"
    )
    observation_fix.add_argument(
        "--message",
        help="original user message naming this ledger and both full commits",
    )
    observation_fix.add_argument(
        "--global-gate-resumption",
        help="the committed act the ledger's resume replays under",
    )
    observation_fix.add_argument(
        "--restore",
        action="append",
        default=[],
        help="a held target IV the committed row omitted; repeatable",
    )
    observation_fix.add_argument(
        "--confirm-no-execution",
        action="store_true",
        help="confirm the original duplicate had no separate attempt, measurement, or state change; requires immutable Git/provenance proof",
    )

    progress = commands.add_parser("progress")
    progress.add_argument("--root", type=Path, default=Path.cwd())
    progress.add_argument("--guide", required=True, help="repository-relative guide")
    progress.add_argument(
        "--json",
        action="store_true",
        help="print the canonical JSON record instead of the rendered display",
    )

    retention = commands.add_parser("retain")
    retention.add_argument("--root", type=Path, default=Path.cwd())
    retention.add_argument("--round", type=int, required=True)
    retention.add_argument("--from", dest="records", type=Path, required=True)
    retention.add_argument("--file", action="append", dest="files", default=[])

    continuation = commands.add_parser(
        "resume",
        help="read-only replay of the exact committed current verification chain",
    )
    continuation.add_argument("--root", type=Path, default=Path.cwd())
    continuation.add_argument("--guide", required=True)
    continuation.add_argument("--verification", required=True)
    continuation.add_argument("--ledger", type=Path, required=True)
    continuation.add_argument(
        "--outcome",
        action="append",
        default=[],
        help="exact committed closing report, in queue order",
    )
    continuation.add_argument(
        "--outcome-accounting",
        type=Path,
        help="provenance-bound entering-ref accounting JSON",
    )
    for command in (observation, continuation):
        command.add_argument(
            "--global-gate-resumption",
            help="exact committed RESUME-nn operator act continuing a GLOBAL_GATE stop",
        )

    correction = commands.add_parser(
        "correct-head",
        help="write the same-attempt successor correcting only a previous head",
    )
    correction.add_argument("--root", type=Path, default=Path("."))
    correction.add_argument("--report", required=True)
    correction.add_argument("--output", type=Path, required=True)

    source_correction = commands.add_parser(
        "correct-source",
        help="write the same-attempt successor correcting only a verification's "
        "Source reports",
    )
    source_correction.add_argument("--root", type=Path, default=Path("."))
    source_correction.add_argument("--report", required=True)
    source_correction.add_argument("--output", type=Path, required=True)

    supplement_correction = commands.add_parser(
        "correct-supplement",
        help="write the same-attempt successor adding a measurement supplement",
    )
    supplement_correction.add_argument("--root", type=Path, default=Path("."))
    supplement_correction.add_argument("--report", required=True)
    supplement_correction.add_argument("--supplement", required=True)
    supplement_correction.add_argument("--output", type=Path, required=True)

    terminal = commands.add_parser(
        "terminal", help="launch/receive the independent protected terminal owner"
    )
    terminal.add_argument("--context", type=Path, required=True)
    terminal_mode = terminal.add_mutually_exclusive_group()
    terminal_mode.add_argument(
        "--collect",
        action="store_true",
        help="receive an already completed native launch without launching again",
    )
    terminal_mode.add_argument(
        "--status",
        action="store_true",
        help="read retained Codex transport status without publishing",
    )
    terminal_mode.add_argument(
        "--recover-aborted",
        type=Path,
        help="reserve one replacement of this proven aborted Codex context; --context names a fresh current context",
    )
    terminal.add_argument("--socket")
    terminal.add_argument(
        "--timeout",
        type=float,
        default=3600,
        help="Codex execution bound (timeout stops its server); Claude caller wait only; default 3600 seconds",
    )

    rehydration = commands.add_parser(
        "replay",
        help="cost-only bootstrap; use resume once current verification exists",
    )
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
                wave=args.wave,
                integration_paths=args.integration_path,
            )
        elif args.command == "report-kit":
            from tools import report_kit

            result = report_kit.generate(
                root=args.root,
                guide=args.guide,
                run_dirs=args.run_dirs,
                collections=args.collections,
                output_dir=args.output_dir,
                runtime=args.runtime,
                catalogue=args.catalogue,
                claude_probes=args.claude_probes,
                report=args.report,
                agy_models_file=args.agy_models,
            )
        elif args.command == "report-route":
            from tools import agy_models

            result = implementation_authorship.resolve_route(
                args.role,
                args.runtime,
                catalogue=args.catalogue,
                probes=args.claude_probes,
                report=(
                    args.report.read_text(encoding="utf-8")
                    if args.report is not None
                    else None
                ),
                listing=agy_models.listing_text(args.agy_models)
                if args.agy_models is not None
                else None,
            )
        elif args.command == "report-author":
            result = report_author(
                role=args.role,
                resolution=args.resolution,
                native=args.native,
                root=args.root,
                draft=args.draft,
                artifact_path=args.artifact_path,
                decisions=args.decisions,
                required_readings=args.required_readings,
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
        elif args.command == "draft":
            facts = json.loads(args.facts.read_text(encoding="utf-8"))
            print(
                report_preflight.render_draft(
                    facts, artifact_path=args.artifact_path, root=args.root
                ),
                end="",
            )
            print(report_preflight.LIMITATION, file=sys.stderr)
            return 0
        elif args.command == "cost-receipt":
            print(
                report_preflight.bind_cost_receipt(
                    args.draft.read_bytes().decode("utf-8"),
                    artifact_path=args.artifact_path,
                    cost=json.loads(args.cost.read_text(encoding="utf-8")),
                ),
                end="",
            )
            return 0
        elif args.command == "admission-envelope":
            print(
                report_preflight.bind_admission_envelope(
                    args.draft.read_bytes().decode("utf-8"),
                    record=json.loads(args.admission.read_text(encoding="utf-8")),
                    root=args.root,
                ),
                end="",
            )
            return 0
        elif args.command == "preflight":
            errors = report_preflight.draft_errors(
                args.draft.read_bytes().decode("utf-8"),
                artifact_path=args.artifact_path,
                role=args.role,
                root=args.root,
                source_reports=args.source_reports,
                require_cost_receipt=args.require_cost_receipt,
            )
            if args.before_verifier is not None:
                if args.role != "implementation":
                    raise RoundCloseError(
                        "--before-verifier requires role implementation"
                        f"; {next_step(NEXT_BEFORE_VERIFIER)}"
                    )
                errors.extend(
                    report_preflight.verifier_readiness_errors(
                        args.draft.read_text(encoding="utf-8"),
                        root=args.root,
                        artifact_path=args.artifact_path,
                        readiness=json.loads(
                            args.before_verifier.read_text(encoding="utf-8")
                        ),
                    )
                )
            if args.required_readings is not None:
                errors.extend(
                    report_preflight.required_readings_errors(
                        args.draft.read_text(encoding="utf-8"),
                        artifact_path=args.artifact_path,
                        required=json.loads(
                            args.required_readings.read_text(encoding="utf-8")
                        ),
                    )
                )
            if args.staged_gate:
                errors.extend(
                    report_preflight.staged_gate_errors(
                        args.draft.read_text(encoding="utf-8"),
                        root=args.root,
                        artifact_path=args.artifact_path,
                    )
                )
            result = {
                "schema": "report-preflight-v1",
                "mechanically_valid": not errors,
                "errors": errors,
                "limitation": report_preflight.LIMITATION,
            }
            print(canonical_json(result), end="")
            return int(bool(errors))
        elif args.command == "package-preflight":
            if args.root is None and args.ledger is None and args.stages is None:
                contract = _phase_contract()
                facts = _package_facts(args.facts)
                bootstrap, terminal_context = _package_bootstrap(contract, facts)
                machine = contract.DeliveryPhaseMachine(
                    pointers=bootstrap,
                    terminal_context=terminal_context,
                    target_cards=frozenset(facts["target_cards"]),
                    target_findings=frozenset(facts["target_findings"]),
                )
                machine.begin_implementation_attempt(
                    guide=bootstrap.current_guide,
                    attempted_cards=frozenset(facts["attempted_cards"]),
                )
                result = {
                    "schema": "package-identity-preflight-v1",
                    "limitation": "identity only; draft package, budget approval and resume evidence unchecked; no execution admission",
                }
            elif any(value is None for value in (args.root, args.ledger, args.stages)):
                raise RoundCloseError(
                    "package-preflight: full draft check needs --root, --ledger and --stages together"
                    f"; {next_step(NEXT_PACKAGE)}"
                )
            else:
                result = replay(
                    facts_file=args.facts,
                    ledger=args.ledger,
                    stages=args.stages,
                    draft_root=args.root,
                )
        elif args.command == "ledger-init":
            result = ledger_init(
                root=args.root,
                facts_file=args.facts,
                cost_predecessor=args.cost_predecessor,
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
            if (args.progress is None) == (not args.progress_render):
                raise RoundCloseError(
                    "observe/progress: pass exactly one of --progress or --progress-render"
                    f"; {next_step(NEXT_OBSERVE)}"
                )
            with _scoped_guard_outputs(args.root):
                rendered = (
                    render_progress(args.root, args.guide_path or args.guide)
                    if args.progress_render
                    else None
                )
                result = observe(
                    root=args.root,
                    ledger=args.ledger,
                    iteration=args.iter,
                    delivery_round=args.delivery_round,
                    phase=args.phase,
                    guide=args.guide,
                    target_subset=args.target_subset,
                    round_cost=args.round_cost,
                    progress=str(rendered["eli5"]) if rendered else str(args.progress),
                    gate=args.gate,
                    terminator=args.terminator,
                    previous=args.previous,
                    outcomes=args.outcome,
                    outcome_accounting=json.loads(args.outcome_accounting.read_text())
                    if args.outcome_accounting
                    else None,
                    global_gate_resumption=args.global_gate_resumption,
                    demote=args.demote,
                    demote_reason=args.demote_reason,
                )
            if rendered is not None:
                result["progress_display"] = rendered["display"]
        elif args.command == "correct-observation":
            from tools import observation_correction

            result = observation_correction.correct(
                root=args.root,
                ledger=args.ledger,
                guide=args.guide,
                verification=args.verification,
                iteration=args.iter,
                redundant_iteration=args.redundant_iter,
                reason=args.reason,
                confirm_no_execution=args.confirm_no_execution,
                native=args.native,
                message=args.message,
                restore=args.restore,
                global_gate_resumption=args.global_gate_resumption,
            )
        elif args.command == "progress":
            result = render_progress(args.root, args.guide)
            if not args.json:
                print(result["display"], end="")
                return 0
        elif args.command == "resume":
            result = resume(
                root=args.root,
                guide=args.guide,
                verification=args.verification,
                ledger=args.ledger,
                outcomes=args.outcome,
                outcome_accounting=json.loads(args.outcome_accounting.read_text())
                if args.outcome_accounting
                else None,
                global_gate_resumption=args.global_gate_resumption,
            )
        elif args.command == "correct-head":
            result = correct_head(
                root=args.root, report=args.report, output=args.output
            )
        elif args.command == "correct-source":
            result = correct_source(
                root=args.root, report=args.report, output=args.output
            )
        elif args.command == "correct-supplement":
            result = correct_supplement(
                root=args.root,
                report=args.report,
                supplement=args.supplement,
                output=args.output,
            )
        elif args.command == "terminal":
            from tools import terminal_owner, terminal_recovery

            if args.status:
                result = terminal_recovery.native_status(args.context)
            elif args.recover_aborted:
                result = terminal_recovery.recover(
                    args.recover_aborted,
                    args.context,
                    socket=args.socket,
                    timeout=args.timeout,
                )
            elif args.collect:
                result = terminal_owner.collect(args.context)
            else:
                result = terminal_owner.launch(
                    args.context, socket=args.socket, timeout=args.timeout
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
    # An agy terminal launch returns its swarm plan; only a collected verdict hands off.
    if args.command == "terminal" and not args.status and "goal_handoff" in result:
        print(result["goal_handoff"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
