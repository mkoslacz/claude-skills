"""One state of a review cycle, folded from the documents HEAD holds.

`read` returns typed facts for every lifecycle document at HEAD, with the versions
its history holds. `fold` returns the state of one Goal package from them. Both read
Git and files, store nothing, and never refuse because of what a document says: what
is missing is named under `owed`, what documents disagree on under `contradictions`.
Only an input raises: a shallow clone, or a path the caller names and HEAD lacks.
`refusals` asks the same rules about one document not committed yet.

The rules are R1 to R15 of
`docs/audits/operator-findings-20261223-1212-closing-path.md` `## Binding rules`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import weakref
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence, Set
from dataclasses import dataclass, field, fields, replace
from functools import cached_property, partial
from hashlib import sha256
from itertools import takewhile
from pathlib import Path, PurePosixPath
from typing import Any, NamedTuple

from markdown_it import MarkdownIt

from tools import attempt_identity, lifecycle_paths, report_preflight, round_close
from tools.durable_projection import SEVERITY_ABBREVIATIONS, SEVERITY_CELL_RE
from tools.lifecycle_paths import PhysicalPath, canonical_ref
from tools.pre_admission_report import (
    pre_admission_blocked_report_errors,
    selects_pre_admission_blocked_form,
)
from tools.reader_dependencies import checked_dependencies
from tools.refusal_route import next_step, untail
from tools.worker_terminal_record import CommittedReport, absent_writer_heads

GUIDE, IMPLEMENTATION, VERIFICATION, OUTCOME, ADJUDICATION = (
    "guide",
    "implementation",
    "verification",
    "outcome",
    "reader adjudication",
)
CYCLE_STATE = ("docs/cycle-state", "docs/plumbrule/cycle-state")
GLOBAL_CHECKS = ("full regression", "quality gates", "holistic audit")
SEVERITIES = {"critical": 0, "medium": 1, "low": 2}
#: The fields of a record that name other documents, by path or by finding. What an
#: outcome measured beyond its own cycle is ignored in history (R1a).
REFERENCES = (
    *("links", "sources", "reports", "feedback", "supersedes", "supplement"),
    *("source_report", "closing_report", "cards", "carried", "resolved"),
)
#: The start of the name of a temporary copy; the id of its process follows.
COPY = "plumbrule-head-"
#: A path where a reader opens a lifecycle document.
OPENED = re.compile(r"docs/(?:plumbrule/)?(?:audits|impl-guides)/[^\s`|,;()#]+\.md")


# --- what one document says ----------------------------------------------------------


@dataclass(frozen=True)
class Record:
    """The facts a rule reads from one document; two versions compare field by field."""

    role: str | None
    package: Mapping[str, str]
    links: tuple[str, ...]
    sources: tuple[str, ...]
    reports: frozenset[str]
    previous: str | None
    feedback: str | None
    supersedes: str | None
    supplement: str | None
    commit: str | None
    mode: str | None
    source_report: str | None
    closing_report: str | None
    cards: Mapping[str, tuple[str, ...]]
    findings: Mapping[str, tuple[str, frozenset[str]]]
    outcomes: Mapping[str, str]
    results: Mapping[str, str]
    carried: Mapping[str, frozenset[str]]
    resolved: Mapping[str, frozenset[str]]
    decisions: Mapping[str, str]
    checks: tuple[bool, ...] | str | None
    corrections: tuple[tuple[Any, ...], ...]
    holistic: frozenset[str]
    round_after_act: tuple[str, ...]
    measured: Mapping[str, frozenset[str]]
    effects: Mapping[str, frozenset[str]]
    admission: str | None
    act: str | None


def _table(lines: Sequence[str], header: str) -> list[list[str]]:
    try:
        rows = round_close._register_rows(lines, header, step="state")[2]
    except round_close.RoundCloseError:
        return []
    return [row for _, row in rows]


def _refs(cell: str) -> frozenset[str]:
    return frozenset(
        canonical_ref(ref) for ref in report_preflight._guard()._extract_refs(cell)
    )


def _measurements(visible: list[str]) -> list[tuple[str, str, str]]:
    """Every measured ref with its class and observable. A cell a row lacks is empty,
    and a row with an empty cell shows no evidence, so it has no class."""
    return [
        (
            ref,
            classification.strip("* `") if all([*row, *[""] * 6][:6]) else "",
            observable,
        )
        for row in _table(
            report_preflight._section(visible, "## Measurements"), "| Finding | Class |"
        )
        for cell, classification, observable in [[*row, "", ""][:3]]
        for ref in _refs(cell)
    ]


def _lost_rows(artifact: Any) -> set[str]:
    """The findings a document's Scope announces and no row of it holds."""
    scope = artifact.handoff.get("Scope", "")
    return set(report_preflight._guard()._bare_ids(scope)) - {*artifact.findings}


def _role(artifact: Any, visible: str, mode: str | None) -> str | None:
    """A document's role from its content, never from its name."""
    if artifact.verifications or round_close.CARD_VERIFICATION.search(visible):
        return VERIFICATION
    if artifact.results or round_close.CARD_RESULTS.search(visible):
        return IMPLEMENTATION
    if artifact.cards:
        return GUIDE
    names = {*artifact.findings, *_lost_rows(artifact)}
    if mode in {"closing", "scoped"} or any(name.startswith("EFF-") for name in names):
        return OUTCOME
    if any(name.startswith("IV-") for name in names):
        return ADJUDICATION
    return None


def _record(path: str, text: str) -> Record:
    guard = report_preflight._guard()
    artifact, _ = guard._artifact_from_text(path, text)
    visible = report_preflight._visible(text)
    shown = "\n".join(visible)
    values = round_close._first_fields(text)

    def named(label: str) -> str | None:
        value = round_close._unquoted(values.get(label))
        if not value or round_close.NONE_VALUE.match(value):
            return None
        return canonical_ref(value)

    mode = round_close._unquoted(values.get("Mode"))
    role = _role(artifact, shown, mode)
    header = round_close.CARD_HEADING.split(shown, maxsplit=1)[0]
    source: Sequence[str] = round_close.source_field(shown) or next(
        round_close._source_tuples(text), ()
    )
    links = tuple(
        canonical_ref(entry.partition("#")[0])
        for entry in (
            *source[:1],
            *round_close.source_entries(values.get("Source guide")),
            *round_close.source_entries(values.get("Impl guide")),
        )
        if entry.partition("#")[0].endswith(".md")
    )
    feed = (
        source[1]
        if len(source) == 2
        else values.get("Previous verification-chain head")
    )
    fed = round_close.MARKDOWN_PATH.search(feed or "")
    cards_named = {
        cells[0]: frozenset(
            canonical_ref(ref if "#" in ref else f"{links[0] if links else ''}#{ref}")
            for cell in cells[1:]
            for ref in guard._naming_mentions(cell)
            if "IMPL-" in ref
        )
        for line in guard._finding_sections(visible)
        if (cells := guard._cells(line)) and guard.FINDING_ID.fullmatch(cells[0])
    }
    measured: dict[str, frozenset[str]] = {}
    for ref, classification, _ in _measurements(visible):
        measured[ref] = measured.get(ref, frozenset()) | {classification}
    checks: tuple[bool, ...] | str | None = None
    # A report blocked before admission imports no checks: its attempt waits for a
    # verifier. The marker alone proves nothing; the whole refusal must read.
    if role == VERIFICATION and (
        not selects_pre_admission_blocked_form(text)
        or pre_admission_blocked_report_errors(
            text, require_missing_coordinate=False, require_receipt_call=False
        )
    ):
        try:
            checks = report_preflight.verification_global_checks(text)
        except report_preflight.DraftError as error:
            checks = untail(error)[0]
    try:
        from tools import global_gate_resumption

        act = global_gate_resumption.reference(text)
    except round_close.RoundCloseError:
        act = None
    superseded = round_close.superseded_report(text)
    turn = round_close.DELIVERY_ROUND_FIELD.search(text) if act else None
    return Record(
        role=role,
        package=round_close._package_identity(text),
        links=links,
        sources=tuple(
            canonical_ref(entry.partition("#")[0])
            for entry in round_close.source_field(header)
        ),
        reports=frozenset(round_close._named_attempts(text)),
        previous=round_close._previous_head(text),
        feedback=canonical_ref(fed[0])
        if fed
        else "none"
        if feed and round_close.NONE_VALUE.match(feed.strip())
        else None,
        supersedes=canonical_ref(superseded) if superseded else None,
        supplement=named("Measurement repair supplement"),
        commit=round_close._unquoted(values.get("Commit")),
        mode=mode,
        source_report=named("Source report"),
        closing_report=named("Closing report") or named("Verification report"),
        cards={
            canonical_ref(card.key): tuple(map(canonical_ref, card.sources))
            for card in artifact.cards
        },
        findings={
            finding: (
                artifact.severities.get(finding, ""),
                cards_named.get(finding, frozenset()),
            )
            for finding in artifact.findings
        },
        outcomes=artifact.verifications,
        results=artifact.results,
        carried=artifact.carried_ivs,
        resolved=artifact.resolved_ivs,
        decisions={
            canonical_ref(ref): "landed"
            if ref in artifact.landed
            else "discharged"
            if ref in artifact.discharges
            else "narrowed"
            if ref in artifact.narrowed
            else "rejected"
            for ref in artifact.decisions
        },
        checks=checks,
        # What another reader takes from the text: a version that says it otherwise
        # must not pass for the one first committed.
        corrections=tuple(
            tuple(_refs(cell) or cell for cell in row)
            for title in ("Repair measurement", "Reader dependency")
            for line in report_preflight._section(visible, f"## {title} verification")
            if (row := guard._cells(line))
        ),
        holistic=frozenset(
            finding
            for finding in artifact.findings
            if guard.finding_is_holistic(artifact, finding)
        ),
        round_after_act=turn.groups() if turn else (),
        measured=measured,
        effects={
            row[0]: _refs(row[3])
            for row in _table(
                report_preflight._section(visible, "## Findings"), "| ID |"
            )
            if row[0].startswith("EFF-") and len(row) > 3
        },
        admission=report_preflight.admission_payload(text)[0]
        if role in {VERIFICATION, OUTCOME}
        else None,
        act=canonical_ref(act) if act else None,
    )


@dataclass(frozen=True, eq=False)
class Document:
    """One version of one lifecycle document; its record is read when it is asked for."""

    path: str
    artifact: Any
    data: Callable[[], bytes] = field(repr=False)
    collision: str | None = None

    @property
    def ref(self) -> str:
        return canonical_ref(self.path)

    @property
    def text(self) -> str:
        return self.data().decode("utf-8", "replace")

    @cached_property
    def record(self) -> Record:
        return _record(self.path, self.text)

    @cached_property
    def fault(self) -> str | None:
        """Why the guard reads nothing, or not all, of this document."""
        if self.collision is not None:
            return f"{self.collision} holds the same identity"
        if self.artifact.errors:
            return "; ".join(self.artifact.errors)
        return None if self.artifact.active else "its Handoff is incomplete"

    @property
    def ruled_on(self) -> frozenset[str]:
        """What a document with a decision table rules on."""
        ruled = report_preflight._guard().DECISION_HEADING in self.text
        return self.named if ruled else frozenset()

    @cached_property
    def named(self) -> frozenset[str]:
        """Every ref a decision row of this document names, cell by cell from the row's
        text: a row the guard cannot take is in no field. A bare ID stands for itself.
        The Handoff's Source and Scope say whose it is. Behind a fence, only
        document paths from those fields and the row's first cell count."""
        guard, handoff = report_preflight._guard(), self.artifact.handoff
        heading = guard.DECISION_HEADING
        rows = report_preflight._section(report_preflight._visible(self.text), heading)
        cells = [guard._cells(line)[0] for line in rows if guard._cells(line)]
        names = ("Source", "Scope")
        said = [handoff.get(name, "") for name in names]
        paths = OPENED.findall(" ".join(said))
        if not handoff:
            lines = self.text.splitlines()
            hidden = guard.Artifact(self.path)
            guard._parse_handoff(lines, hidden)
            rows = guard._section(lines, heading)
            quoted = [row[0] for line in rows if (row := guard._cells(line))]
            quoted.extend(hidden.handoff.get(name, "") for name in names)
            paths += OPENED.findall(" ".join(quoted))
        refs = map(_refs, [*cells, *said])
        return frozenset(map(canonical_ref, paths)).union(
            *map(guard._bare_ids, cells), *refs
        )

    @cached_property
    def guides(self) -> frozenset[str]:
        """The guides whose cards this document's own rows name.

        A terminal ledger, the document that names its live register, repeats card
        outcomes and is no report.
        """
        rows = [*self.artifact.verifications, *self.artifact.results]
        if (
            not rows
            and self.fault
            and "Live register" not in round_close._first_fields(self.text)
        ):
            rows = round_close.CARD_REF_ROW.findall(self.text)
        return frozenset(canonical_ref(row.rpartition("#")[0]) for row in rows)

    @cached_property
    def ambiguous_report(self) -> frozenset[str] | None:
        """The guides a report with conflicting roles or owners names."""
        text = self.text
        implementation, verification = (
            self.artifact.results,
            self.artifact.verifications,
        )
        if not (implementation or verification):
            return None
        owners = {
            canonical_ref(entries[0])
            for value in report_preflight.standalone_sources(text)
            if (entries := round_close.source_entries(value))
            and OPENED.fullmatch(entries[0])
        } | {
            canonical_ref(path)
            for label in ("Source guide", "Impl guide")
            for value in round_close._visible_fields(text, label)
            for path in OPENED.findall(value)
        }
        if implementation and verification:
            return self.guides.union(self.record.links, owners)
        return frozenset(owners) if len(owners) > 1 else None


# --- the reading ---------------------------------------------------------------------


class Change(NamedTuple):
    """One commit's change of one path: the versions before it and the one after."""

    commit: str
    order: int
    before: tuple[str, ...]
    after: str
    path: str
    merge: bool


@dataclass(frozen=True, eq=False)
class Facts:
    root: Path
    head: str
    analysis: Any
    documents: Mapping[str, Document]
    drafts: Mapping[str, Document]
    history: Mapping[str, tuple[Change, ...]]
    tree: Mapping[str, str]
    blobs: Mapping[str, bytes]
    ledger: str | None
    #: A folder whose lifecycle documents are HEAD's: the root, or a copy of them.
    clean: Path
    as_written: bool = True  # R11; the old machine reads the current documents

    def text(self, path: str) -> str | None:
        """What HEAD holds at one path, or None."""
        ref = canonical_ref(path)
        if ref in self.documents:
            return self.documents[ref].text
        data = self.blobs.get(self.tree.get(path, ""))
        return None if data is None else data.decode("utf-8", "replace")

    def order(self, ref: str) -> int:
        changes = self.history.get(ref)
        return changes[0].order if changes else len(self.history)

    @cached_property
    def refused(self) -> dict[str, list[str]]:
        """What the guard refuses, by the document that carries the error."""
        found: dict[str, list[str]] = {}
        for error in self.analysis.errors:
            carrier = error.partition(": ")[0].partition("#")[0]
            found.setdefault(canonical_ref(carrier), []).append(error)
        return found

    @cached_property
    def _versions(self) -> dict[tuple[str, str], Document]:
        return {}

    def texts(self, path: str) -> list[str]:
        """What one path held, oldest version first and HEAD's last."""
        changes = self.history.get(canonical_ref(path), ()) if self.as_written else ()
        old = [
            self.blobs[change.after].decode("utf-8", "replace")
            for change in changes
            if change.after in self.blobs
        ]
        held = self.text(path)
        return old if held is None else [*old, held]

    def version(self, ref: str, blob: str) -> Document | None:
        held = self.documents.get(ref)
        if held is not None and self.tree.get(held.path) == blob:
            return held
        if blob not in self.blobs:
            return None
        if (ref, blob) not in self._versions:
            path, data = held.path if held else ref, self.blobs[blob]
            self._versions[ref, blob] = Document(
                path,
                report_preflight._guard()._artifact_from_text(
                    path, data.decode("utf-8", "replace")
                )[0],
                lambda: data,
            )
        return self._versions[ref, blob]

    def first_versions(self, ref: str) -> Iterator[tuple[str, Document]]:
        """Each version that made the document active where no version before it was."""
        for change in self.history.get(ref, ()):
            after = self.version(ref, change.after)
            if after is None or not after.artifact.active:
                continue
            before = [self.version(ref, blob) for blob in change.before]
            if not any(old is not None and old.artifact.active for old in before):
                yield change.commit, after

    def placing(self, ref: str) -> tuple[Document, ...]:
        """The versions that give a document its place in a cycle, the deciding one
        first (R11): each first active one, then HEAD's."""
        firsts = self.first_versions(ref) if self.as_written else ()
        return (*(first for _, first in firsts), self.documents[ref])

    def placed(self, fits: Callable[[Document], bool]) -> dict[str, Document]:
        """Every document with a placing version that ``fits``, as that version."""
        found = {
            ref: next(filter(fits, self.placing(ref)), None) for ref in self.documents
        }
        return {
            ref: document for ref, document in found.items() if document is not None
        }

    def ancestor(self, earlier: str, later: str) -> bool:
        argv = ["git", "-C", str(self.root), "merge-base", "--is-ancestor"]
        return (
            subprocess.run(
                [*argv, earlier, later], capture_output=True, check=False
            ).returncode
            == 0
        )


def _git(root: Path, *arguments: str, stdin: bytes | None = None) -> bytes:
    argv = ["git", "-C", str(root), *arguments]
    result = subprocess.run(argv, input=stdin, capture_output=True, check=False)
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise round_close.RoundCloseError(f"state: {detail}; {next_step()}")
    return result.stdout


def _name(raw: bytes) -> str:
    return raw.decode("utf-8", "backslashreplace")


def _history(
    root: Path, head: str, folders: Sequence[str]
) -> dict[str, tuple[Change, ...]]:
    """Every version of every path under ``folders``, oldest first, in one `git log`.

    `--full-history` keeps a branch whose change a merge dropped, and `-c` shows the
    content only a merge wrote. A move is no version of its own: an exact one is
    followed to the path it came from, and both artifact roots are one identity.
    """
    listed = _git(
        root,
        *("-c", "log.showRoot=true", "log", "--full-history", "--topo-order"),
        *("--reverse", "--raw", "-c", "--no-abbrev", "--no-renames", "-z"),
        *("--format=%x01%H", head, "--", *folders),
    )
    commits: list[tuple[str, dict[str, tuple[set[str], set[str]]]]] = []
    merges: set[str] = set()
    tokens = iter(listed.split(b"\0"))
    for token in tokens:
        token = token.lstrip(b"\n")
        if token.startswith(b"\x01"):
            commits.append((token[1:].decode(), {}))
        elif token.startswith(b":"):
            parents = len(token) - len(token.lstrip(b":"))
            blobs = token.decode().split()[parents + 1 : 2 * parents + 2]
            merges |= {commits[-1][0]} if parents > 1 else set()
            before, after = commits[-1][1].setdefault(
                canonical_ref(_name(next(tokens))), (set(), set())
            )
            before.update(blob for blob in blobs[:-1] if blob.strip("0"))
            after.update(blob for blob in blobs[-1:] if blob.strip("0"))
    found: dict[str, list[Change]] = {}
    for order, (commit, changed) in enumerate(commits):
        gone = {
            blob: ref
            for ref, (before, after) in changed.items()
            if not after
            for blob in before
        }
        moves = {
            ref: gone[blob]
            for ref, (before, after) in changed.items()
            if not before
            for blob in after & gone.keys()
        }
        for ref, origin in moves.items():
            found[ref] = [*found.get(ref, ()), *found.pop(origin, ())]
        for ref in changed.keys() - moves.keys() - set(moves.values()):
            before, after = changed[ref]
            found.setdefault(ref, []).append(
                Change(
                    commit,
                    order,
                    tuple(sorted(before)),
                    next(iter(after), ""),
                    ref,
                    commit in merges,
                )
            )
    return {ref: tuple(changes) for ref, changes in found.items()}


def _blobs(root: Path, wanted: Iterable[str]) -> dict[str, bytes]:
    """The content of every wanted object, in one `cat-file --batch`."""
    names = sorted(set(wanted) - {""})
    if not names:
        return {}
    out = _git(root, "cat-file", "--batch", stdin="\n".join(names).encode() + b"\n")
    found, at = {}, 0
    for name in names:
        end = out.index(b"\n", at)
        header = out[at:end].split()
        at = end + 1
        if len(header) == 3 and header[1] == b"blob":
            size = int(header[2])
            found[name] = out[at : at + size]
            at += size + 1
    return found


def _analysis(analysis: Any, artifacts: list[Any]) -> Any:
    """The guard's analysis over other versions of the same documents."""
    guard = report_preflight._guard()
    active = [artifact for artifact in artifacts if artifact.active]
    aliases, _ = guard.finding_identity_aliases(active)
    return replace(
        analysis,
        artifacts=artifacts,
        finding_aliases=aliases,
        resolved_findings=guard.resolved_iv_closures(active, aliases)[0],
    )


def _planned(root: Path, head: str) -> list[str]:
    """Every register HEAD holds, wherever it lies: it names its Cycle plan."""
    argv = ["git", "-C", str(root), "grep", "-l", "-z", "-F", "**Cycle plan:**"]
    listed = subprocess.run(
        [*argv, head, "--", "*.md"], capture_output=True, check=False
    ).stdout
    return [_name(entry).partition(":")[2] for entry in listed.split(b"\0") if entry]


def _stage_table(ledger: str) -> str | None:
    head, found, tail = ledger.rpartition("-ledger-")
    return f"{head}-stages-{tail}" if found else None


def _sweep() -> None:
    """Remove the copies of HEAD's documents that a killed process left behind."""
    for left in Path(tempfile.gettempdir()).glob(f"{COPY}*"):
        owner = re.fullmatch(rf"{COPY}([0-9]+)-[^-]+", left.name)
        if owner is None or not (left / ".git/commondir").is_file():
            continue
        try:
            os.kill(int(owner[1]), 0)
        except ProcessLookupError:
            shutil.rmtree(left, ignore_errors=True)
        except (OSError, OverflowError):
            continue  # alive, not ours to ask, or no id at all


def read(
    root: Path,
    draft: Mapping[str, str] | None = None,
    ledger: Path | None = None,
    *,
    as_written: bool = True,
    revision: str = "HEAD",
) -> Facts:
    """The lifecycle documents at a Git revision, their versions, and the named ledger.

    The guard reads a copy when the working tree differs from the revision. ``draft`` maps the
    path of a document not committed yet to its text; no state counts it. Without
    ``as_written`` no rule holds a document to its first version, and a shallow
    clone is read.
    """
    root = root.resolve()
    guard = report_preflight._guard()
    head, shallow = (
        _git(root, "rev-parse", revision, "--is-shallow-repository").decode().split()
    )
    if shallow == "true" and as_written:
        raise round_close.RoundCloseError(
            "state: a cycle is read from the whole history; this clone is shallow"
            f"; {next_step(round_close.NEXT_UNSHALLOW)}"
        )
    named = ledger and ledger.resolve().relative_to(root).as_posix()
    own = [path for path in (named, _stage_table(named or "")) if path]
    if ledger is None:
        own = _planned(root, head)
    folders = [*guard.ARTIFACT_PATHSPECS, *CYCLE_STATE, *own]
    # A ledger moved within its own folder left its rows' first writes there.
    # Without a name, a ledger at the root of the repository may have been deleted.
    moved = [f":(glob){PurePosixPath(named or 'x').with_name('*ledger*.md')}"]
    history = _history(root, head, [*folders, *moved])
    beside = [ref for ref in history if not ref.startswith((*folders,))]
    tree: dict[str, str] = {}
    for entry in _git(root, "ls-tree", "-r", "-z", head, "--", *folders, *beside).split(
        b"\0"
    ):
        meta, _, name = entry.partition(b"\t")
        if name.endswith((b".md", b".json")):
            tree[_name(name)] = meta.split()[2].decode()
    if named and named not in tree:
        raise round_close.RoundCloseError(
            f"state: HEAD does not hold the ledger {named}"
            f"; {next_step(round_close.NEXT_COMMIT.replace('<path>', named))}"
        )
    paths = [path for path in tree if path.startswith(guard.ARTIFACT_ROOTS)]
    paths = [path for path in paths if path.endswith(".md")]
    shown = {path.relative_to(root).as_posix() for path in guard._discover(root)[0]}

    def same(path: str) -> bool:
        try:
            data = lifecycle_paths.read_artifact_bytes(root, PhysicalPath(path))
        except OSError:
            return False
        return path in shown and guard._blob_id(data, tree[path]) == tree[path]

    changed = {path for path in paths if not same(path)}
    held = {canonical_ref(path) for path in tree}
    wanted = {tree[path] for path in changed}
    wanted |= {
        blob
        for path, blob in tree.items()
        if "-open-refs-" in path
        or path.endswith(".md")
        and not path.startswith(guard.ARTIFACT_ROOTS)
    }
    for ref, changes in history.items():
        versions = {change.after for change in changes}
        register = ref in own or re.search(r"ledger[^/]*$|-stages-", ref)
        if any(change.path.endswith(".md") for change in changes) and (
            register
            or len(versions - {""}) > 1
            or ref not in held
            and not ref.startswith(CYCLE_STATE)
        ):
            wanted |= versions
    blobs = _blobs(root, wanted)

    def content(path: str) -> bytes:
        if path in changed:
            return blobs[tree[path]]
        return lifecycle_paths.read_artifact_bytes(root, PhysicalPath(path))

    clean = root
    if changed or shown - set(paths):
        _sweep()
        prefix = f"{COPY}{os.getpid()}-"
        clean = Path(tempfile.mkdtemp(prefix=prefix)).resolve()
        shared = _git(
            root, "rev-parse", "--path-format=absolute", "--git-common-dir"
        ).decode()
        (clean / ".git").mkdir()
        (clean / ".git/HEAD").write_text(f"{head}\n", encoding="utf-8")
        (clean / ".git/commondir").write_text(shared, encoding="utf-8")
        _git(clean, "read-tree", head)
        for path in paths:
            (clean / path).parent.mkdir(parents=True, exist_ok=True)
            (clean / path).write_bytes(content(path))
        for path in own:
            if path in tree and path not in paths:
                (clean / path).parent.mkdir(parents=True, exist_ok=True)
                (clean / path).write_bytes(blobs[tree[path]])
    analysis = guard.analyze(clean)
    if clean is not root:  # the copy goes with the last facts that share its analysis
        weakref.finalize(analysis, shutil.rmtree, clean, ignore_errors=True)
    documents: dict[str, Document] = {}
    for artifact in sorted(analysis.artifacts, key=lambda item: str(item.path)):
        path = artifact.path
        first = documents.get(canonical_ref(path))
        documents[canonical_ref(path)] = (
            Document(path, artifact, partial(content, path))
            if first is None
            else replace(first, collision=path)
        )
    return Facts(
        root=root,
        head=head,
        analysis=analysis,
        documents=documents,
        drafts={
            canonical_ref(path): Document(
                path,
                guard._artifact_from_text(path, text)[0],
                text.encode,
            )
            for path, text in (draft or {}).items()
        },
        history=history,
        tree=tree,
        blobs=blobs,
        ledger=named or None,
        clean=clean,
        as_written=as_written,
    )


# --- the chain -----------------------------------------------------------------------


class Act(NamedTuple):
    """What an operator's Global-gate resumption act continues."""

    decision: str
    kind: str
    ledger: str | None
    report: str | None
    stopped: str
    kept: bool


def _act(facts: Facts, ref: str | None) -> Act | None:
    """What an act says as it was first written (R11)."""
    texts = facts.texts((ref or "").rpartition("#")[0])
    return next(filter(None, (_act_in(text, str(ref)) for text in texts)), None)


def act_faults(
    facts: Facts, act: Act, namers: Sequence[Document], unsaid: list[str]
) -> Iterator[str]:
    """Why a resumption act continues nothing: what its own reader refuses, and what it
    says of a stop that is not the one its blocked report shows.

    The reader asks that the commits an act names are ancestors of HEAD. A rewritten
    history leaves an honest act behind; then the digests are held against HEAD.
    """
    from tools import global_gate_resumption as gate

    path, _, name = act.decision.rpartition("#")
    text = facts.text(path) or ""
    (section,) = gate._act_sections(text, name)
    named = [
        [field.strip("`") for field in gate._field_values(section, f"{label}{part}")]
        for label in (gate.BLOCKED_LABEL, gate.LEDGER_LABEL, "Latest implementation")
        for part in ("", " commit", " SHA256")
    ]
    bound = [named[at : at + 3] for at in range(0, 9, 3) if named[at + 1]]
    if all(facts.ancestor(commit[0], facts.head) for _, commit, _ in bound):
        for item in namers:
            yield from (
                f"{item.path}: {untail(error)[0]}"
                for error in gate.report_errors(item.text, facts.clean)
            )
    else:
        other = [
            f"HEAD holds another {', '.join(held)} than the one it approves"
            for held, _, digest in bound
            for data in [facts.documents.get(canonical_ref(held[0]) if held else "")]
            if data is None or [sha256(data.data()).hexdigest()] != digest
        ]
        yield from other
        unsaid += [
            f"{act.decision}: HEAD holds the documents this act names, but none of its "
            "commits, so the approval itself was not judged"
        ] * (not other)
    blocked = facts.documents.get(act.report or "")
    if blocked is not None:
        failed = {
            said.removesuffix(" is not PASS") for said in unpassed_checks(blocked)
        }
        approved = gate._field_values(section, "Failed global checks")
        if [failed] != [{*value.strip("`").split(", ")} for value in approved]:
            yield (
                f"it approves {', '.join(approved)}, and {blocked.path} failed "
                f"{', '.join(sorted(failed)) or 'no global check'}"
            )


def _act_in(text: str, ref: str) -> Act | None:
    from tools import global_gate_resumption as gate

    sections = gate._act_sections(text, ref.rpartition("#")[2])
    if len(sections) != 1:
        return None

    def value(label: str) -> str | None:
        values = gate._field_values(sections[0], label)
        return values[0] if len(values) == 1 else None

    latest, blocked = value("Latest implementation"), value(gate.BLOCKED_LABEL)
    if latest is None or re.fullmatch(r"`[^`\n]+`", latest) is None:
        return None
    blocked = blocked and blocked.strip("`")
    return Act(
        ref,
        value("Kind") or gate.KIND,
        canonical_ref((value(gate.LEDGER_LABEL) or "").strip("`")) or None,
        None if blocked in (None, gate.PRE_VERIFY) else canonical_ref(str(blocked)),
        canonical_ref(latest[1:-1]),
        value("Scope") == gate.SCOPE_KEPT,
    )


class Round(NamedTuple):
    """One attempt: its guide, what fed it, its reports and its first verification.

    ``misfed`` are the reports that name another feedback than their verification,
    ``unnamed`` those of a verified attempt that no verification names.
    """

    guide: str
    feedback: str
    act: str | None
    reports: tuple[Document, ...]
    check: Document | None
    stopped: bool
    misfed: tuple[Document, ...]
    unnamed: tuple[Document, ...]


@dataclass(frozen=True, eq=False)
class Segment:
    """One guide of a chain, with its verifications and its attempts in order."""

    guide: Document
    source: Document | None
    effect: Document | None
    checks: tuple[Document, ...]
    rounds: tuple[Round, ...]

    @cached_property
    def turns(self) -> dict[str, int]:
        """The attempt each implementation report belongs to, by its place."""
        return {
            report.ref: place
            for place, item in enumerate(self.rounds)
            for report in item.reports
        }


@dataclass(frozen=True, eq=False)
class Chain:
    """The guides of one package in replan order, and every report that does not fit."""

    segments: tuple[Segment, ...]
    guides: Mapping[str, Document]
    standing: Mapping[str, str]
    adjudications: tuple[Document, ...]
    placed: frozenset[str]
    spent: int
    faults: tuple[str, ...]
    #: Supersessions a report claims in vain; its attempt keeps its place all the same.
    unproven: tuple[str, ...]

    @property
    def checks(self) -> tuple[Document, ...]:
        return tuple(check for part in self.segments for check in part.checks)

    @property
    def head_unavailable(self) -> str | None:
        """Why this chain has no one head and no round count, or None."""
        return "; ".join(self.faults) or None

    @property
    def rounds(self) -> tuple[Round, ...]:
        return tuple(item for part in self.segments for item in part.rounds)

    @cached_property
    def reports(self) -> frozenset[str]:
        """The reports whose findings are this chain's: what its cards cite, its
        verifications and the adjudications linked to it."""
        return frozenset(
            {
                source.rpartition("#")[0]
                for guide in self.guides.values()
                for sources in guide.record.cards.values()
                for source in sources
            }
            | {*self.standing}
            | {report.ref for report in self.adjudications}
        )

    @property
    def head(self) -> Document | None:
        return self.segments[-1].checks[-1] if self.segments[-1].checks else None


def package_guides(facts: Facts, goal: str) -> dict[str, Document]:
    """Every guide that names ``goal`` as its Goal doc (R8)."""
    name = PurePosixPath(goal).name
    return facts.placed(
        lambda document: (
            bool(document.artifact.cards)
            and name in document.text
            and document.record.role == GUIDE
            and document.record.package.get("Goal doc") == goal
        )
    )


def guide_chain(facts: Facts, guide: str) -> Chain:
    """The chain of one guide: its Goal package's, or outside one, every guide its
    replans' only Source links to it."""
    own = facts.placing(canonical_ref(guide))[0]
    goal = own.record.package.get("Goal doc")
    if goal is not None:
        return chain(facts, package_guides(facts, goal) or {own.ref: own})
    guides, size = {own.ref: own}, 0
    while size != len(guides):
        size = len(guides)
        for ref, document in facts.documents.items():
            if not document.artifact.cards or len(document.record.sources) != 1:
                continue
            source = facts.documents.get(document.record.sources[0])
            if source is None or source.record.role != VERIFICATION:
                continue
            before = [
                facts.documents[link]
                for link in source.record.links
                if link in facts.documents and facts.documents[link].artifact.cards
            ]
            if ref in guides or before and before[0].ref in guides:
                guides |= {item.ref: item for item in (document, *before[:1])}
    return chain(facts, guides)


def _as_written(facts: Facts, document: Document, faults: list[str]) -> Document:
    """The document as HEAD holds it while HEAD states the facts it was first
    committed with, else the version that placed it (R11).

    A fact changed since is named and counts for nothing until it is restored.
    """
    held = facts.documents[document.ref]
    for commit, first in facts.first_versions(document.ref) if facts.as_written else ():
        if first is held:
            continue
        moved = [
            item.name
            for item in fields(Record)
            if getattr(first.record, item.name) != getattr(held.record, item.name)
        ]
        if moved or not held.artifact.active:
            said = f"{', '.join(moved)} changed" if moved else held.fault
            faults.append(
                f"{held.path}: {said} since its first version in {commit[:12]}"
            )
            return first if document is held else document
    return held


def _members(
    facts: Facts, guides: Mapping[str, Document], faults: list[str]
) -> tuple[dict[str, list[Document]], list[Document]]:
    """The reports of these guides by the cards their rows name (R8, R9), and the
    reports without card rows that link to one of them or name their Goal: a reader
    adjudication has no place in the chain, only its findings count."""
    package = next(iter(guides.values())).record.package
    goal = package.get("Goal doc")
    parent = package.get("Parent cycle")
    stems = tuple(PurePosixPath(ref).stem for ref in guides)
    needles = (*stems, PurePosixPath(goal).stem) if goal else stems
    reports: dict[str, list[Document]] = {ref: [] for ref in guides}
    adjudications = []

    def belongs(item: Document) -> bool:
        if item.guides or item.artifact.cards:
            return bool(item.guides & guides.keys())
        if not any(needle in item.text for needle in needles):
            return False
        record = item.record
        if record.role not in {VERIFICATION, IMPLEMENTATION, ADJUDICATION}:
            return False
        return bool(guides.keys() & set(record.links)) or (
            record.role == ADJUDICATION
            and goal is not None
            and record.package.get("Goal doc") == goal
            and record.package.get("Parent cycle", parent) == parent
        )

    placed = facts.placed(belongs)
    for ref, held in facts.documents.items():
        if ref in guides:
            continue
        document = placed.get(ref, held)
        name = PurePosixPath(ref).stem
        if (
            document is held
            and held.fault
            and (
                belongs(held)
                or round_close._role(ref) in {"impl-report", "verify-report"}
                and name.startswith(tuple(f"{stem}-" for stem in stems))
            )
        ):
            faults.append(
                f"{held.path}: names a guide of this cycle and cannot be read: "
                f"{held.fault}"
            )
        if ref not in placed:
            continue
        document = _as_written(facts, document, faults)
        if not document.artifact.active or not belongs(document):
            continue
        record, rows = document.record, document.guides & guides.keys()
        linked = [link for link in record.links if link in guides]
        if record.role == ADJUDICATION:
            adjudications.append(document)
        if record.role not in {VERIFICATION, IMPLEMENTATION}:
            continue
        owner = next((link for link in linked if link in rows or not rows), None)
        if owner is None:
            owner = min(rows)
            if record.links:
                faults.append(
                    f"{document.path}: its rows name cards of {owner}, its links "
                    f"name {record.links[0]}"
                )
        other = round_close._other_package(guides[owner].record.package, record.package)
        if other:
            faults.append(
                f"{document.path}: its rows name cards of {owner}, its fields "
                f"another Goal package: {', '.join(other)}"
            )
        reports[owner].append(document)
    return reports, adjudications


def _rounds(
    facts: Facts,
    guide: str,
    checks: Sequence[Document],
    reports: Sequence[Document],
    fed: Callable[[str | None], str | None],
    faults: list[str],
    unproven: list[str],
    given: str | None,
) -> tuple[Round, ...]:
    """The attempts on one guide, one for each feedback and pre-verify act (R13). An
    act stops the attempt it binds once a report or the caller (``given``) names it.

    What fed an attempt is the previous head of the verification that names it; the
    report's own cell counts only while no verification does.
    """
    by_ref = {report.ref: report for report in reports}
    proven: dict[str, str] = {}
    disputed = set()
    for report in reports:
        said = report.record.supersedes
        if said is None:
            continue
        try:
            round_close.attempt_lineage(facts.clean, report.text, report.path)
            proven[report.ref] = said
        except round_close.RoundCloseError as error:
            disputed.add(report.ref)
            unproven.append(
                f"{report.path}: it says it supersedes {said} and does not prove it, "
                f"so both count: {untail(error)[0]}"
            )
    place = {"none": 0, **{check.ref: n for n, check in enumerate(checks, 1)}}

    def original(ref: str) -> str:
        while proven.get(ref) in by_ref:
            ref = proven[ref]
        return ref

    def identity(
        feedback: str, ref: str
    ) -> tuple[attempt_identity.AttemptIdentity, str | None]:
        report = by_ref.get(ref)
        act = report.record.act if report is not None else None
        resumed = _act(facts, act)
        if resumed is None or resumed.report or resumed.stopped == report.ref:  # type: ignore[union-attr]
            act = None
        return (
            replace(
                attempt_identity.report_identity((guide, feedback), None, ()),
                context=act,
            ),
            ref if ref in disputed else None,
        )

    keys: dict[str, tuple[attempt_identity.AttemptIdentity, str | None]] = {}
    found: dict[
        tuple[attempt_identity.AttemptIdentity, str | None], Document | None
    ] = {}
    for check in checks:
        for named in sorted(check.record.reports) or [check.ref]:
            start = original(named)
            if start not in keys:
                keys[start] = identity(fed(check.record.previous) or "none", named)
                found.setdefault(keys[start], check)
    for report in sorted(reports, key=lambda item: facts.order(item.ref)):
        start = original(report.ref)
        if start not in keys:
            feedback = fed(report.record.feedback)
            if report.record.feedback is None or feedback not in place:
                faults.append(
                    f"{report.path}: no verification names it, and the previous head "
                    f"it names is no verification of its guide"
                )
            keys[start] = identity(feedback or "none", report.ref)
            found.setdefault(keys[start], None)
    stopped = {
        original(resumed.stopped)
        for name in (given, *(key.context for key, _ in found))
        if (resumed := _act(facts, str(name))) is not None
    }
    measured = {original(ref) for check in checks for ref in check.record.reports}
    rounds = []
    for key, verified in found.items():
        own = tuple(
            report for report in reports if keys.get(original(report.ref)) == key
        )
        identity_, _ = key
        feedback = str(identity_.feedback[0])  # type: ignore[index]
        rounds.append(
            Round(
                guide,
                feedback,
                str(identity_.context) if identity_.context else None,
                own,
                verified,
                verified is None
                and any(original(report.ref) in stopped for report in own),
                tuple(
                    report
                    for report in own
                    if verified and (fed(report.record.feedback) or "none") != feedback
                ),
                tuple(
                    report
                    for report in own
                    if verified and original(report.ref) not in measured
                ),
            )
        )
    return tuple(
        sorted(
            rounds,
            key=lambda item: (
                place.get(item.feedback, len(place)),
                item.act is not None,
            ),
        )
    )


def _effect_origins(outcomes: Iterable[Document]) -> dict[str, str]:
    """Every re-emission stays with its original source."""
    origins: dict[str, str] = {}
    for outcome in outcomes:
        source = outcome.record.source_report or outcome.ref
        origins[outcome.ref] = origins.get(source, source)
    return origins


def chain(
    facts: Facts, guides: Mapping[str, Document], act: str | None = None
) -> Chain:
    """The one reader of a chain: guides in replan order, verifications by their
    previous heads, attempts by what fed them, and everything that fits nowhere."""
    faults: list[str] = []
    guides = {ref: _as_written(facts, guide, faults) for ref, guide in guides.items()}
    members, adjudications = _members(facts, guides, faults)
    own: dict[str, dict[str, Document]] = {}
    standing: dict[str, str] = {}
    for guide, reports in members.items():
        checks = {
            item.ref: item for item in reports if item.record.role == VERIFICATION
        }
        retired = round_close._retried_blocks(
            {item.path: item.text for item in checks.values()}
        )
        for ref in retired:
            record = checks.pop(ref).record
            standing[ref] = str(record.supersedes or record.previous or "none")
        own[guide] = checks

    def stands(ref: str | None) -> str | None:
        seen = set()
        while ref in standing and ref not in seen:
            seen.add(ref)
            ref = standing[str(ref)]
        return None if ref == "none" else ref

    owner = {ref: guide for guide, checks in own.items() for ref in checks}
    source: dict[str, tuple[str, Document | None]] = {}
    for guide, document in guides.items():
        for entry in document.record.sources:
            effect = facts.placing(entry)[0] if entry in facts.documents else None
            if effect is not None and effect.record.role != OUTCOME:
                effect = None
            head = stands(effect.record.closing_report if effect else entry)
            if head in owner and owner[str(head)] != guide:
                source[guide] = (str(head), effect)
        root = document.record.package.get("First guide")
        if guide not in {root, *source} and (
            root in guides
            or any(
                round_close._role(entry) == "verify-report"
                and entry.startswith("docs/impl-guides/")
                and entry not in facts.documents
                for entry in document.record.sources
            )
        ):
            faults.append(
                f"{document.path}: its Source is no verification or closing outcome "
                "of this chain"
            )
    # Different effects read at a common root head are queued work. The
    # closing outcome of one branch feeds the next guide without changing
    # the verification named by its own Source outcome.
    predecessors = {guide: head for guide, (head, _) in source.items()}
    effect_sources = {
        guide: effect for guide, (_, effect) in source.items() if effect is not None
    }
    emitted = {effect.ref: guide for guide, effect in effect_sources.items()}
    origins = _effect_origins(
        sorted(effect_sources.values(), key=lambda item: facts.order(item.ref))
    )
    measured = (
        facts.placed(
            lambda item: (
                item.record.mode == "closing"
                and item.record.source_report in emitted
                and not item.record.findings
            )
        )
        if len(emitted) > 1
        else {}
    )

    def reaches(head: str | None, start: str) -> bool:
        """Whether a verification ends the branch ``start`` opened, IV replans included."""
        guide, seen = owner.get(head or ""), set()
        while guide is not None and guide not in seen:
            if guide == start:
                return True
            seen.add(guide)
            guide = owner.get(source[guide][0]) if guide in source else None
        return False

    for guide in effect_sources:
        # The guides give the order of the branches: one plan follows another,
        # while one commit may hold the outcomes of several roots.
        siblings = {
            origins[earlier.ref]
            for other, earlier in effect_sources.items()
            if other != guide
            and source[other][0] == source[guide][0]
            and (guide not in facts.history or facts.order(other) < facts.order(guide))
        }
        closings = [
            item
            for item in measured.values()
            if origins[str(item.record.source_report)] in siblings
            and reaches(
                stands(item.record.closing_report),
                emitted[str(item.record.source_report)],
            )
            and (
                guide not in facts.history or facts.order(item.ref) < facts.order(guide)
            )
        ]
        if closings:
            prior = max(closings, key=lambda item: facts.order(item.ref))
            predecessors[guide] = str(stands(prior.record.closing_report))

    orders: dict[str, tuple[Document, ...]] = {}
    followed = set(predecessors.values())
    for guide, checks in own.items():
        first = {None, *guides[guide].record.sources}
        first |= {source[guide][0]} if guide in source else set()
        before = {ref: stands(check.record.previous) for ref, check in checks.items()}
        for ref, previous in before.items():
            if previous not in checks and previous not in first:
                faults.append(
                    f"{checks[ref].path}: its previous head {previous} is no "
                    f"verification of {guide}"
                )
            if previous not in checks:
                before[ref] = None
        followed |= {ref for ref in before.values() if ref}
        placed: list[str] = []
        level: list[str] = []
        while level or not placed:
            wanted: list[str | None] = [*level] or [None]
            reached = {ref for ref in checks if before[ref] in wanted}
            level = sorted(reached.difference(placed), key=facts.order)
            placed += level
            if not level:
                break
        if len(placed) < len(checks):
            faults.append(f"the verifications of {guide} follow each other in a circle")
        orders[guide] = tuple(checks[ref] for ref in placed)
    started = {
        guide
        for guide, reports in members.items()
        if any(item.record.role == IMPLEMENTATION for item in reports)
    }

    def replaced(guide: str) -> bool:
        """Whether an unstarted guide gives way to another of its source: one with
        work, or, if it names several Sources, which no launch admits, one that
        names one."""
        several = len(guides[guide].record.sources) > 1
        return guide not in started and any(
            source[other] == source[guide]
            and (other in started or several and len(guides[other].record.sources) == 1)
            for other in source
        )

    ends = [ref for ref in owner if ref not in followed]
    ends += [guide for guide in source if not own[guide] and not replaced(guide)]
    if len(ends) > 1:
        faults.append(
            "the chain has more than one end: "
            + ", ".join(
                sorted((guides.get(ref) or own[owner[ref]][ref]).path for ref in ends)
            )
        )
    end = max(ends, key=facts.order, default=None) or max(
        guides,
        key=lambda ref: (
            ref in started,
            ref == guides[ref].record.package.get("First guide"),
            facts.order(ref),
        ),
    )
    route = [owner.get(end, end)]
    while route[0] in predecessors and owner[predecessors[route[0]]] not in route:
        route.insert(0, owner[predecessors[route[0]]])
    rounds = {}
    unproven: list[str] = []
    for guide in guides:
        first = {"none", *guides[guide].record.sources, *source.get(guide, ())[:1]}

        def fed(ref: str | None, first: set[Any] = first) -> str | None:
            head = "none" if ref is None or ref == "none" else stands(ref) or "none"
            return "none" if head in first else head

        rounds[guide] = _rounds(
            facts,
            guide,
            orders[guide],
            [item for item in members[guide] if item.record.role == IMPLEMENTATION],
            fed,
            faults,
            unproven,
            act,
        )
    return Chain(
        segments=tuple(
            Segment(
                guides[guide],
                own[owner[source[guide][0]]][source[guide][0]]
                if guide in source
                else None,
                source[guide][1] if guide in source else None,
                orders[guide],
                rounds[guide],
            )
            for guide in route
        ),
        guides=guides,
        standing={ref: str(stands(ref)) for ref in standing}
        | {ref: ref for ref in owner},
        adjudications=tuple(adjudications),
        placed=frozenset(
            item.ref for items in (*members.values(), adjudications) for item in items
        )
        | guides.keys(),
        spent=sum(map(len, rounds.values())),
        faults=tuple(dict.fromkeys(faults)),
        unproven=tuple(unproven),
    )


# --- the state -----------------------------------------------------------------------


@dataclass(frozen=True, eq=False)
class Cycle:
    """What every rule asks about: the chain, the roots and what the guard says is open."""

    facts: Facts
    chain: Chain
    roots: tuple[str, ...]
    floor: int
    opened: frozenset[str]
    decided: Mapping[str, list[tuple[str, str]]]
    outcomes: tuple[Document, ...]
    refused: frozenset[str]
    acts: Mapping[str, Act]
    promoted: frozenset[str]
    parent_findings: frozenset[str]

    def finding(self, ref: str) -> str:
        return str(self.facts.analysis.canonical_finding(ref))

    def owns(self, ref: str) -> bool:
        """Whether a finding belongs to this cycle: its roots, chain or outcomes."""
        report = ref.rpartition("#")[0]
        return (
            ref in self.parent_findings
            or report in self.chain.reports
            or report in self.roots
            or any(outcome.ref == report for outcome in self.outcomes)
        )

    @cached_property
    def own(self) -> frozenset[str]:
        """This cycle's documents: its roots, plan, chain and outcomes."""
        guides = self.chain.guides.values()
        plans = {guide.record.package.get("Parent cycle", "") for guide in guides}
        outcomes = {outcome.ref for outcome in self.outcomes}
        chain = self.chain.placed | self.chain.standing.keys()
        return chain.union(self.roots, plans, outcomes)

    @cached_property
    def goals(self) -> frozenset[str]:
        """The Goal doc this cycle's guides name; a guide outside a package names none."""
        named = {
            guide.record.package.get("Goal doc") for guide in self.chain.guides.values()
        }
        return frozenset(filter(None, named))

    @cached_property
    def carded(self) -> frozenset[str]:
        """Every finding a card of this cycle's guides cites."""
        return frozenset(
            self.finding(source)
            for guide in self.chain.guides.values()
            for sources in guide.record.cards.values()
            for source in sources
        )

    def rank(self, ref: str) -> int:
        """A finding's severity; a word nobody can read counts as critical."""
        word = SEVERITY_CELL_RE.fullmatch(
            report_preflight._guard().finding_severity(self.facts.analysis, ref)
        )
        name = word["word"].lower() if word else ""
        return SEVERITIES.get(SEVERITY_ABBREVIATIONS.get(name, name), 0)

    @cached_property
    def discharged(self) -> dict[str, set[str]]:
        return {
            ref: {canonical_ref(card) for _, card in cited}
            for ref, cited in round_close._discharged_cards(self.facts.analysis).items()
        }

    def closed_by_decision(self, card: str, sources: Iterable[str]) -> bool:
        refs = [self.finding(source) for source in sources]
        return bool(refs) and all(
            card in self.discharged.get(ref, ())
            or any(word != "discharged" for _, word in self.decided.get(ref, ()))
            for ref in refs
        )

    def refused_unstarted(
        self, part: Segment, card: str, sources: Iterable[str]
    ) -> bool:
        """Whether the operator rejected a card no report of its guide attempted."""
        return not any(
            card in report.record.results
            for item in part.rounds
            for report in item.reports
        ) and _all_rejected(self.facts, self.decided, sources)

    @cached_property
    def heads(self) -> tuple[Document | None, ...]:
        """The head each stage ended at; an EFF replan starts the next stage (R3)."""
        stages: list[Document | None] = []
        for part in self.chain.segments:
            if part.effect is not None or not stages:
                stages.append(None)
            if part.checks:
                stages[-1] = part.checks[-1]
        return tuple(stages)

    @cached_property
    def unread_effect_roots(self) -> tuple[str, ...]:
        """Every root owes an outcome when delivery continues into effects."""
        if not any(item.record.effects for item in self.outcomes):
            return ()
        return tuple(
            root for root in self.roots if not self.measuring(root, self.heads[0])
        )

    def measuring(self, source: str, head: Document | None) -> list[Document]:
        """The closing outcomes that count for one source at one head (R3, R7)."""
        return [
            outcome
            for outcome in self.outcomes
            if head is not None
            and measured_a_card(head)
            and outcome.ref not in self.refused
            and outcome.record.mode == "closing"
            and outcome.record.source_report == source
            and self.chain.standing.get(str(outcome.record.closing_report)) == head.ref
        ]


def measured_a_card(check: Document) -> bool:
    """Whether a verification read any card; `not checked` is an abstention."""
    return any(word != "not checked" for word in check.record.outcomes.values())


def measured_findings(record: Record) -> frozenset[str]:
    """R1: measured is what a row calls `achieved`, or what an EFF of the report names."""
    named = frozenset(ref for refs in record.effects.values() for ref in refs)
    return named | {
        ref for ref, classes in record.measured.items() if classes == {"achieved"}
    }


def closing_readings(cycle: Cycle, outcomes: Sequence[Document]) -> set[str]:
    """A later class C without its EFF leaves an open cycle owing a new reading."""
    measured: set[str] = set()
    facts = cycle.facts
    for outcome in outcomes:
        counted = {cycle.finding(ref) for ref in measured_findings(outcome.record)}
        missing = {
            cycle.finding(ref)
            for ref, classes in outcome.record.measured.items()
            if "C" in classes
        } & (measured - counted)
        if missing:
            written = next(facts.first_versions(outcome.ref), (None,))[0]
            first = cycle.chain.segments[0].guide
            introduced = next(facts.first_versions(first.ref), (None,))[0]
            complete = (
                written is not None
                and introduced is not None
                and facts.ancestor(introduced, f"{written}^")
                and fold(
                    read(facts.root, revision=f"{written}^"),
                    first.record.package["Goal doc"],
                ).complete
            )
            if not complete:
                measured -= missing
        measured |= counted
    return measured


def rejected_in_time(cycle: Cycle, ref: str, outcomes: Sequence[Document]) -> bool:
    """R2: a rejection is too late only when the outcome was already committed."""
    reports = [path for path, word in cycle.decided.get(ref, ()) if word == "rejected"]
    first = [
        next(cycle.facts.first_versions(outcome.ref), (None,))[0]
        for outcome in outcomes
    ]
    for path in reports:
        written = next(cycle.facts.first_versions(canonical_ref(path)), (None,))[0]
        if not any(
            before
            and written
            and before != written
            and cycle.facts.ancestor(before, written)
            for before in first
        ):
            return True
    return False


def unmeasured_findings(cycle: Cycle) -> list[tuple[str, str]]:
    """R2, R3: carded findings of a root source that no closing outcome measures."""
    owed = []
    for root in cycle.roots:
        outcomes = cycle.measuring(root, cycle.heads[0])
        measured = closing_readings(cycle, outcomes)
        owed += [
            (root, ref)
            for ref in sorted(cycle.carded - measured)
            if ref.rpartition("#")[0] == root
            and not rejected_in_time(cycle, ref, outcomes)
        ]
    return owed


def unmeasured_effects(cycle: Cycle) -> list[str]:
    """R3: carded effects no outcome read at the head their own replan ended at."""
    owed = []
    stage = 0
    for part in cycle.chain.segments:
        stage += part.effect is not None
        for ref in sorted(
            {
                cycle.finding(ref)
                for refs in part.guide.record.cards.values()
                for ref in refs
            }
        ):
            source = ref.rpartition("#")[0]
            if (
                "#EFF-" in ref
                and ref not in cycle.decided
                and source in {outcome.ref for outcome in cycle.outcomes}
            ):
                outcomes = cycle.measuring(source, cycle.heads[stage])
                if ref not in closing_readings(cycle, outcomes):
                    owed.append(ref)
    return owed


def uncarded_findings(cycle: Cycle) -> list[str]:
    """R2: open findings with neither a card nor a decision, of the root sources and,
    whatever their prefix, of the cycle's own documents."""
    own = cycle.own | {
        ref
        for ref, document in cycle.facts.documents.items()
        if document.ruled_on and concerns(cycle, document)
    }
    return [
        ref
        for ref in sorted(cycle.opened - cycle.carded)
        if ref in cycle.parent_findings or ref.rpartition("#")[0] in own
    ]


def unpassed_checks(head: Document | None) -> list[str]:
    """R4: the global checks of the head verification that are not `PASS`."""
    checks = head.record.checks if head is not None else ()
    if isinstance(checks, str):
        return [checks]
    return [
        f"{name} is not PASS"
        for name, passed in zip(GLOBAL_CHECKS, checks or (), strict=False)
        if not passed
    ]


class Cards(NamedTuple):
    verified: frozenset[str]
    dirty: frozenset[str]
    unmeasured: frozenset[str]
    failing: frozenset[str]
    downgrades: frozenset[str]


def _attempted(part: Segment, named: Set[str]) -> frozenset[str] | None:
    """The cards of the attempt a verification reads: every report of the newest round
    it names one of, never those of an older attempt it names beside them."""
    for item in reversed(part.rounds):
        if named & {report.ref for report in item.reports}:
            return frozenset(
                card for report in item.reports for card in report.record.results
            )
    return None


def _unbacked_verdict(
    card: str, attempted: Set[str] | None, previously_verified: Set[str]
) -> str | None:
    if attempted is None or card in attempted or card in previously_verified:
        return None
    return f"{card}: was neither attempted nor previously verified"


def card_states(cycle: Cycle, gaps: list[str]) -> Cards:
    """R5, R6: which cards are verified, dirty or measured by nobody.

    A card that failed again after a `verified` is open until every IV of that
    downgrade that names it is closed, and dirty when no IV does.
    """
    newest: dict[str, tuple[str, Document]] = {}
    verified: set[str] = set()
    downgrades: set[str] = set()
    dirty: set[str] = set()
    wiped: set[str] = set()
    parts = cycle.chain.segments
    for part in parts:
        for check in part.checks:
            act = cycle.acts.get(check.ref)
            failed_checks = unpassed_checks(check)
            if check is cycle.chain.head and act is None and failed_checks:
                continue
            attempted = (
                None if failed_checks else _attempted(part, check.record.reports)
            )
            was = {
                card
                for card in part.guide.record.cards.keys() & newest.keys()
                if newest[card][0] == "verified"
            }
            for card, outcome in check.record.outcomes.items():
                if act is not None and not act.kept:
                    wiped.add(card)
                    continue
                if outcome == "not checked":
                    continue
                if outcome == "verified":
                    if reason := _unbacked_verdict(card, attempted, was):
                        gaps.append(f"{check.path}: {reason}")
                        continue
                    verified.add(card)
                elif card in verified:
                    downgrades |= naming_ivs(cycle, check, card)
                newest[card] = (outcome, check)
    unmeasured: set[str] = set()
    for part in parts:
        waiting = [check.ref for check in part.checks[-1:]] + [
            report.ref
            for item in part.rounds
            if item.check is None
            for report in item.reports
        ]
        recovering = part is parts[-1] and any(
            ref in cycle.acts and not cycle.acts[ref].kept for ref in waiting
        )
        for card, sources in part.guide.record.cards.items():
            measured = newest.get(card)
            if card in verified:
                if measured is not None and measured[0] != "verified":
                    dirty |= set() if naming_ivs(cycle, measured[1], card) else {card}
            elif measured is not None or recovering or card in wiped:
                if not cycle.closed_by_decision(card, sources):
                    dirty.add(card)
            elif not cycle.refused_unstarted(part, card, sources):
                unmeasured.add(card)
    return Cards(
        frozenset(verified),
        frozenset(dirty),
        frozenset(unmeasured),
        frozenset(
            card for card, (outcome, _) in newest.items() if outcome != "verified"
        ),
        frozenset(downgrades),
    )


def naming_ivs(cycle: Cycle, check: Document, card: str) -> set[str]:
    """The IVs one verification emits or carries for one card."""
    return {
        cycle.finding(f"{check.ref}#{name}")
        for name, (_, cards) in check.record.findings.items()
        if name.startswith("IV-") and card in cards
    } | {
        cycle.finding(ref)
        for ref, cards in check.record.carried.items()
        if card in cards
    }


def open_ivs(cycle: Cycle, cards: Cards) -> tuple[frozenset[str], frozenset[str]]:
    """The chain's open, uncarded IVs: target work, and those held below the floor."""
    emitted = {
        cycle.finding(f"{check.ref}#{name}")
        for check in cycle.chain.checks
        for name in check.record.findings
        if name.startswith("IV-")
    }
    left = frozenset(emitted & cycle.opened) - cycle.carded
    below = held_low(cycle, cards, left)
    return left - below, below


def held_low(cycle: Cycle, cards: Cards, ivs: frozenset[str]) -> frozenset[str]:
    """The IVs below the floor that name no downgrade and were never a target."""
    return frozenset(
        ref
        for ref in ivs - cards.downgrades - cycle.promoted
        if cycle.rank(ref) > cycle.floor
    )


def open_effects(cycle: Cycle) -> list[tuple[Document, tuple[str, ...]]]:
    """R15: what each outcome of the chain reported that nobody carded or decided."""
    return [
        (outcome, refs)
        for outcome in cycle.outcomes
        if (
            refs := tuple(
                ref
                for name in outcome.record.findings
                if name.startswith("EFF-")
                and (ref := cycle.finding(f"{outcome.ref}#{name}"))
                in cycle.opened - cycle.carded
            )
        )
    ]


EMPTY_EVIDENCE = report_preflight.CLASS_PLACEHOLDERS | {"...", "…", "not measured"}


def goal_criteria(facts: Facts, goal: str) -> tuple[str, ...]:
    return tuple(
        row.split("|")[1].strip()
        for row in round_close._bc_rows(facts.text(goal) or "")
    )


def criterion_judgments(outcome: Document) -> dict[str, str] | None:
    """The judged Goal criteria, or None where the report has no row that judges one."""
    section = report_preflight._section(
        report_preflight._visible(outcome.text), "## Business criteria"
    )
    header = next(
        (
            line
            for line in section
            if [cell.strip() for cell in line.split("|")]
            == ["", "Criterion", "Judgment", "Evidence", ""]
        ),
        None,
    )
    judgments: dict[str, str] = {}
    for row in _table(section, header) if header else ():
        if row == ["Criterion", "Judgment", "Evidence"]:
            continue  # a header without its separator line
        name = row[0].strip("* `")
        proven = (
            len(row) == 3
            and row[2].strip("*_ `").casefold() not in EMPTY_EVIDENCE
            and name not in judgments
        )
        judgments[name] = row[1].strip("* `") if proven else ""
    return judgments or None


def criterion_effects(outcome: Document) -> dict[str, str]:
    return {
        criterion: f"{outcome.ref}#{row[0]}"
        for row in _table(
            report_preflight._section(
                report_preflight._visible(outcome.text), "## Findings"
            ),
            "| ID |",
        )
        if len(row) > 3 and row[0] in outcome.record.effects
        for criterion in round_close.effect_criteria(row[3])
    }


def open_criterion_effects(cycle: Cycle) -> dict[str, str]:
    """The open EFF of each unmet criterion: another root need not report it again."""
    return {
        name: ref
        for outcome in cycle.outcomes
        if outcome.ref not in cycle.refused
        for name, effect in criterion_effects(outcome).items()
        if (ref := cycle.finding(effect)) in cycle.opened
    }


def goal_debt(cycle: Cycle, goal: str) -> tuple[dict[str, str], str | None]:
    """Keep earlier EFFs open, and read a missing EFF from the latest judgment."""
    criteria = goal_criteria(cycle.facts, goal)
    if not criteria:
        return {}, None
    unmet: dict[str, str] = {}
    source = None
    reported = open_criterion_effects(cycle)
    for outcome in cycle.outcomes:
        if (
            outcome.ref in cycle.refused
            or outcome.record.mode != "closing"
            or (judgments := criterion_judgments(outcome)) is None
        ):
            continue
        head = _measured_head(cycle, outcome.record.source_report or "")
        if (
            head is None
            or cycle.chain.standing.get(outcome.record.closing_report or "") != head.ref
        ):
            continue
        unmet = {ref: reason for ref, reason in unmet.items() if "#BC-" not in ref}
        source = None
        effects = criterion_effects(outcome)
        for name in criteria:
            word = judgments.get(name)
            if word == "met":
                continue
            effect = effects.get(name) or reported.get(name)
            ref = cycle.finding(effect) if effect else f"{outcome.ref}#{name}"
            unmet[ref] = (
                f"{name} is {word if word in {'not met', 'not measured'} else 'not judged'}"
            )
            if not effect:
                source = outcome.record.source_report
    return unmet, source


def unadmitted(
    facts: Facts, documents: Sequence[Document]
) -> tuple[dict[str, str], tuple[str, ...]]:
    """R7: why each verification or outcome does not count, by its admission, and
    for one that counts, the writer commits it names that no longer exist."""
    refused: dict[str, str] = {}
    owners: dict[str, str] = {}
    passed: dict[str, str] = {}
    for document in documents:
        text = document.text
        if selects_pre_admission_blocked_form(text):
            continue
        payload, defects = report_preflight.admission_payload(text)
        if document.record.role == OUTCOME and document.fault:
            defects = [document.fault, *defects]
        if payload is None:
            defects = defects or ["it has no independent admission"]
        else:
            commit = re.match(r"[0-9a-f]{40}\Z", document.record.commit or "")
            defects = [
                *defects,
                *round_close.validate_record_bytes(
                    payload,
                    admitted_head=commit[0]
                    if commit and document.record.role == VERIFICATION
                    else None,
                    root=facts.root,
                    committed=CommittedReport(document.path, document.data()),
                ),
            ]
            run = report_preflight.launch_identities(payload).get("no_history_run_id")
            if run and owners.setdefault(run, document.path) != document.path:
                defects.append(f"its run id is also that of {owners[run]}")
        if defects:
            refused[document.ref] = f"{document.path}: " + untail(defects)[0]
        elif payload is not None:
            passed[document.path] = payload
    gaps = tuple(
        f"{path}: writer commits that no longer exist: "
        + ", ".join(f"{owner} {head}" for owner, head in absent)
        for path, absent in absent_writer_heads(facts.root, passed).items()
    )
    return refused, gaps


#: The columns the state reads from a ledger row, beside its number.
LEDGER_COLUMNS = (
    "Delivery round",
    "exact left(n)",
    "exact target subset",
    "Current guide",
    "Terminator",
)
#: Tables as a reader sees them; the guard's own parser knows none.
_TABLES = MarkdownIt("commonmark").enable("table")


class Ledger(NamedTuple):
    """A ledger's rows by column name, sorted by number, and what nobody can read."""

    path: str
    rows: tuple[dict[str, str], ...]
    faults: tuple[str, ...] = ()

    def spent(self, index: int) -> int:
        """The rounds one row counts, as its number or as `0 (bootstrap)`."""
        cell = self.rows[index].get("Delivery round", "") if self.rows else ""
        return int(cell.split()[0]) if cell else 0

    def targets(self, index: int = -1, *names: str) -> frozenset[str]:
        """The refs one row lists as its targets, or in the columns ``names``."""
        row = self.rows[index] if self.rows else {}
        cells = ",".join(
            row.get(name, "") for name in names or ("exact target subset",)
        )
        return frozenset(map(canonical_ref, round_close._ledger_refs(cells)))


def _shown_rows(lines: Sequence[str], columns: Sequence[str]) -> set[int]:
    """The lines Markdown shows as rows of a table `_register_rows` takes for this one."""
    shown: set[int] = set()
    # The parser runs past the end of a quoted table that no line break closes.
    for token in _TABLES.parse("\n".join([*lines, ""])):
        at = token.map[0] if token.map else 0
        if token.type == "thead_open":
            head = at
            words = [cell.strip() for cell in lines[at].strip("| ").split("|")]
            ours = words[0] == columns[0] and bool({*words[1:]} & {*columns[1:]})
        elif token.type == "tr_open" and token.level == 2 and ours and at != head:
            shown.add(at)
    return shown


def read_ledger(
    text: str, path: str = "the ledger", needed: Sequence[str] = LEDGER_COLUMNS
) -> Ledger:
    """The one reader of a ledger's rows; every reader of a ledger asks it.

    It takes a line that starts with a bar and has every column, a number and no
    white space but spaces. Two things are faults: a number that stands twice, and a
    line Markdown shows as a row of this table that was not taken. Text a reader does
    not see is no row, and neither a gap nor another order is a fault.
    """
    guard = report_preflight._guard()
    _, visible, quoted = guard._reader_visible(text)
    lines = ["" if at in quoted else line for at, line in enumerate(visible)]
    try:
        start, _, found = round_close._register_rows(
            lines, round_close.LEDGER_HEADER, step="state", numbered=False
        )
    except round_close.RoundCloseError as error:
        return Ledger(path, (), (f"{path}: {untail(error)[0]}",))
    columns = guard._cells(lines[start])
    faults = [
        f"{path}: its table has {columns.count(name) or 'no'} column {name}, not one"
        for name in needed
        if columns.count(name) != 1
    ]
    rows: list[dict[str, str]] = []
    places = {place for place, _ in found} | _shown_rows(lines, columns)
    for place in sorted(places - {start}):
        line = lines[place]
        cells = guard._cells(line)
        row = dict(zip(columns, cells, strict=False))
        if (
            line.startswith("|")
            and len(cells) == len(columns)
            and line.split() == [word for word in line.split(" ") if word]
            and re.fullmatch(r"[0-9]+", row["Iter"])
            and re.fullmatch(
                r"[0-9]+(?: \(bootstrap\))?", row.get("Delivery round", "0")
            )
        ):
            rows.append(row)
        elif line.strip("| "):
            faults.append(
                f"{path}: line {place + 1} is no row of its table; write it as "
                f"`observe` does: {line}"
            )
    if not rows:
        faults.append(f"{path}: it holds no observation row that can be read")
    rows.sort(key=lambda row: int(row["Iter"]))
    numbers = [int(row["Iter"]) for row in rows]
    faults += [
        f"{path}: O({number}) stands twice; keep the row that was committed first"
        for number in sorted({n for n in numbers if numbers.count(n) > 1})
    ]
    return Ledger(path, tuple(rows), tuple(faults))


def _numbered(text: str, header: str) -> list[tuple[str, tuple[str, ...]]]:
    """A register's rows as (number, other cells); a stage row's number is its place."""
    if header == round_close.LEDGER_HEADER:
        return [
            (row["Iter"], tuple(row.values())[1:]) for row in read_ledger(text).rows
        ]
    rows = _table(text.splitlines(), header)
    return [(str(place), tuple(row)) for place, row in enumerate(rows)]


Table = Sequence[tuple[str, tuple[str, ...]]]


def first_written(
    versions: Iterable[tuple[Sequence[Table], Table, bool]],
) -> list[tuple[str, tuple[str, ...]]]:
    """R12: every row as the version wrote it that first held its number, under the
    number it has to stand at: only a merge gives a written row another one.

    ``versions`` pairs the tables before a commit, one for each parent, with the
    table after it and whether the commit is a merge, oldest first.
    """
    places: dict[tuple[str, tuple[str, ...]], str] = {}
    for before, after, merge in versions:
        written = {row for table in before for row in table}
        free = [row for row in after if merge and row not in written]
        for first, place in places.items():
            row = (place, first[1])
            moved = next((new for new in free if new[1] == row[1]), None)
            if moved and row in written and row not in after:
                free.remove(moved)
                places[first] = moved[0]
        known = {number for number, _ in written}
        for row in after:
            if row[0] not in known:
                places.setdefault(row, row[0])
    return list(dict.fromkeys((place, cells) for (_, cells), place in places.items()))


def _snapshots(facts: Facts, ledger: str) -> re.Pattern[str]:
    """The names a ledger's retained snapshots carry; one kept from before a rename of
    the ledger carries its old name."""
    names = {ledger, *(change.path for change in facts.history.get(ledger, ()))}
    stems = "|".join(re.escape(PurePosixPath(name).stem) for name in sorted(names))
    return re.compile(rf".*/(?:{stems})-open-refs-([0-9]+)\.json")


def _moved_on(first: Sequence[str], now: Sequence[str]) -> bool:
    """Whether a stage row only went forward: a stage not yet done holds no fact."""

    def forward(old: str, new: str) -> bool:
        before, after = round_close._stage_rank(old), round_close._stage_rank(new)
        return old == new or before in {0, 1} and (after or 0) >= before

    return len(first) == len(now) and all(map(forward, first, now))


def changed_rows(facts: Facts, path: str) -> list[str]:
    """R12: the first-written rows of a ledger and its stage table HEAD lost or rewrote."""
    wrong = []
    for register, header in (
        (path, round_close.LEDGER_HEADER),
        (_stage_table(path), round_close.STAGE_HEADER),
    ):
        if register is None or register not in facts.tree:
            continue

        def table(blob: str, header: str = header) -> Table:
            return _numbered(
                facts.blobs.get(blob, b"").decode("utf-8", "replace"), header
            )

        standing = table(facts.tree[register])
        stages = header == round_close.STAGE_HEADER
        wrong += [
            f"{register}: the row first written as | {f'{place} | ' * (not stages)}"
            f"{' | '.join(cells)} | is not at HEAD; restore it there"
            for place, cells in first_written(
                (
                    [table(blob) for blob in change.before],
                    table(change.after),
                    change.merge,
                )
                for change in facts.history.get(register, ())
            )
            if not (
                any(_moved_on(cells, row) for _, row in standing)
                if stages
                else (place, cells) in standing
            )
        ]
    retained = _snapshots(facts, path)
    # The history knows a document by its shared identity, the tree by its path.
    held = {str(canonical_ref(name)): blob for name, blob in facts.tree.items()}
    return wrong + [
        f"{ref}: this retained snapshot changed since its first version"
        if ref in held
        else f"{changes[-1].path}: HEAD lost this retained snapshot; restore it there"
        for ref, changes in facts.history.items()
        if retained.fullmatch(ref) and held.get(ref) != changes[0].after
    ]


def unretained(facts: Facts, ledger: Ledger | None) -> tuple[str, ...]:
    """The line for a newest row whose snapshot HEAD's history does not hold, a
    squash's trace, or holds another set than the row says; it blocks nothing."""
    if ledger is None or not ledger.rows:
        return ()
    number = int(ledger.rows[-1]["Iter"])
    name = f"{PurePosixPath(ledger.path).stem}-open-refs-{number}.json"
    retained = _snapshots(facts, ledger.path)
    held = [
        changes[0].after
        for ref, changes in facts.history.items()
        if (match := retained.fullmatch(ref)) and int(match[1]) == number
    ]
    if held:
        blob = facts.blobs.get(held[-1]) or _blobs(facts.root, held[-1:])[held[-1]]
        try:
            kept = json.loads(blob)
            digest, count = str(kept["digest"]), kept["cardinality"]
        except (ValueError, KeyError, TypeError):
            return (f"{name}: the retained snapshot of O({number}) cannot be read",)
        said = ledger.rows[-1].get("O(n) digest + cardinality", "")
        # An older row may print the digest short.
        if not said or digest[:16] in said and said.endswith(f"· {count}"):
            return ()
        return (
            f"{ledger.path}: O({number}) says {said} and its retained snapshot "
            f"`{digest}` · {count}; the next observe refuses until they agree",
        )
    folder = round_close.EVIDENCE_ROOT / f"round-{ledger.spent(-1)}"
    return (
        f"{(folder / name).as_posix()}: HEAD's history holds no such snapshot of "
        f"O({number}); when what `finding_guard.py open` prints at the commit that "
        "wrote that row has the row's digest and count, a file with exactly these "
        "`refs` is the `--previous` of the next observe, which checks the digest itself",
    )


def _spellings(guides: Mapping[str, Document]) -> set[str]:
    """The names a register's text may give these guides: identity and path."""
    return {*guides, *(guide.path for guide in guides.values())}


def lost_content(
    cycle: Cycle, ledger: Ledger | None, documents: Iterable[Document]
) -> list[str]:
    """R11: what one of this cycle's ``documents`` names, or an earlier commit held as an
    active document of this cycle, and HEAD does not hold where a reader opens it. A
    register may move wherever HEAD holds it."""
    facts, names = cycle.facts, _spellings(cycle.chain.guides)
    held = set(facts.tree.values())
    opened = {facts.tree[document.path] for document in facts.documents.values()}
    lost: dict[str, str] = {}
    for ref, changes in facts.history.items():
        last = next((change for change in reversed(changes) if change.after), None)
        if last is None or last.after in opened:
            continue
        if ref in facts.documents or ref in facts.drafts:
            continue
        report = OPENED.fullmatch(last.path) is not None
        if ref in facts.tree and not report:
            continue
        versions = [
            document
            for change in changes
            if (document := facts.version(change.path, change.after)) is not None
        ]
        register = ref == _stage_table(ledger.path if ledger else "") or any(
            _table(document.text.splitlines(), round_close.LEDGER_HEADER)
            for document in versions
        )
        if (
            register
            and last.after not in held
            and any(name in document.text for document in versions for name in names)
            or report
            and any(
                document.artifact.active and concerns(cycle, document)
                for document in versions
            )
        ):
            lost[last.path] = "an earlier commit holds it"
    stages = _stage_table(ledger.path if ledger else "") or ""
    finished = [
        cell
        for row in _table(
            (facts.text(stages) or "").splitlines(), round_close.STAGE_HEADER
        )
        for cell in row
        if round_close._stage_rank(cell) == 2
    ]
    for path, named in (
        (stages, str(finished)),
        *(
            (item.path, str([getattr(item.record, name) for name in REFERENCES]))
            for item in documents
        ),
    ):
        for ref in map(canonical_ref, OPENED.findall(named)):
            if ref not in facts.documents:
                lost[ref] = f"{path} names it"
    return [
        f"{ref}: HEAD does not hold this document where a reader opens it, and {why}; "
        "restore it there"
        for ref, why in lost.items()
    ]


def lost_observation(cycle: Cycle, ledger: Ledger) -> list[str]:
    """What the newest row and the newest retained snapshot of the ledger name and HEAD
    does not show: a finding nobody emits, a guide outside the chain, the row itself."""
    facts, path, row = cycle.facts, ledger.path, ledger.rows[-1]
    retained = _snapshots(facts, path)
    kept = {
        int(match[1]): name
        for name in facts.tree
        if (match := retained.fullmatch(name))
    }
    newest = max(kept, default=0)
    snapshot = kept.get(newest, "")
    listed = round_close._ledger_refs(facts.text(snapshot) or "")
    columns = ("exact left(n)", "exact entered(n)", "exact target subset")
    named = {str(canonical_ref(ref)): snapshot for ref in listed}
    named |= dict.fromkeys(ledger.targets(-1, *columns), path)
    analysis = facts.analysis
    emitted = {*map(canonical_ref, (*analysis.findings, *analysis.finding_aliases))}
    drafted = {
        ref
        for ref, draft in facts.drafts.items()
        if draft.record.role == GUIDE
        and draft.record.package.get("Goal doc") in cycle.goals
    }
    lost = [
        f"{path}: it has no row O({newest}) and HEAD retains {snapshot}; restore it"
    ]
    return [
        *(lost if newest > int(row["Iter"]) else ()),
        *(
            f"{ref}: {where} names this finding and no document at HEAD emits it; "
            "restore the report that does"
            for ref, where in sorted(named.items())
            if ref not in emitted
        ),
        *(
            f"{guide}: {path} names it as the Current guide of O({row['Iter']}) and it "
            "is no guide of this Goal package; restore it with its Goal doc line"
            for guide in map(
                canonical_ref, OPENED.findall(row.get("Current guide", ""))
            )
            if guide not in cycle.chain.guides and guide not in drafted
        ),
    ]


def misplaced(cycle: Cycle) -> list[str]:
    """R8, R9: a document that follows this cycle and has no place in it: a report that
    links to a guide of it, or a guide without a readable Goal doc line or card that
    plans its findings. A guide of another Goal is another package."""
    chain_ = cycle.chain
    ends = {*chain_.standing, *(outcome.ref for outcome in cycle.outcomes)}
    placed = {*chain_.placed, *ends, *cycle.roots}
    # A report without readable rows counts where a verification names it.
    placed |= {ref for check in chain_.checks for ref in check.record.reports}
    names = {PurePosixPath(ref).name for ref in (*chain_.guides, *ends)}
    wrong = []
    for ref, document in cycle.facts.documents.items():
        text = "" if ref in placed else document.text
        if not any(name in text for name in names):
            continue
        record, follows = document.record, set[str]()
        goal, planning = record.package.get("Goal doc"), bool(document.artifact.cards)
        if planning and goal is None or record.role is None and goal in cycle.goals:
            follows = {*record.sources} & ends
        if not planning and (
            round_close._role(ref) in {"impl-report", "verify-report"}
            or ref.startswith("docs/impl-guides/")
            and record.role != OUTCOME
            and record.reports
        ):
            follows |= {*record.links} & chain_.guides.keys()
        wrong += [
            f"{document.path}: it follows {link} and has no place in this cycle: its "
            "Goal doc line, card headings or card rows cannot be read or name another "
            "guide; restore them"
            for link in sorted(follows)[:1]
        ]
    return wrong


def misstated(cycle: Cycle, part: Segment, wrong: list[str], unsaid: list[str]) -> None:
    """R8: what a guide or a report of the chain says about its own place that is not
    so. A field it leaves out is no fault: it may be younger than the report."""
    guide, first = part.guide, cycle.chain.segments[0].guide
    package = first.record.package
    if other := round_close._other_package(package, guide.record.package):
        wrong.append(
            f"{guide.path}: it names another {', '.join(other)} than {first.path}"
        )
    held = cycle.facts.documents
    wrong += [
        f"{item.path}: no row of its Card results can be read"
        for item in (*(held[ref] for ref in part.turns), *part.checks)
        if item.record.role == IMPLEMENTATION and not item.artifact.results
    ]
    for attempt in part.rounds:
        unsaid += [
            f"{report.path}: it names {report.record.feedback} as the head that fed it, "
            f"and its verification names {attempt.feedback}"
            for report in attempt.misfed
        ]
        unsaid += [
            f"{report.path}: no verification names this report; "
            f"{attempt.check and attempt.check.path} verified another one of its attempt"
            for report in attempt.unnamed
        ]
    turns, newest = part.turns, 0
    for check in part.checks:
        source = next(round_close._source_tuples(check.text), [])
        said = None if source[2:] in ([], ["none"]) else canonical_ref(source[2])
        if len(source) == 3 and said != check.record.previous:
            wrong.append(
                f"{check.path}: its Source names {said} as the previous head, its field "
                f"{check.record.previous}"
            )
        named = check.record.reports
        for ref in sorted(named & held.keys() - turns.keys()):
            if guide.ref in held[ref].record.links:
                unsaid.append(f"{held[ref].path}: none of its card rows can be read")
            else:
                wrong.append(
                    f"{check.path}: it names {ref} as its implementation report, and "
                    f"that is none of {guide.path}"
                )
        turn = max((turns[ref] for ref in named & turns.keys()), default=newest)
        if turn < newest:
            wrong.append(
                f"{check.path}: it measures an attempt again after a later one was "
                "verified; measure the newest"
            )
        newest = max(turn, newest)


def misbound(cycle: Cycle, part: Segment) -> Iterator[str]:
    """An IV that names no card and is not holistic, both, or a card nobody planned."""
    cards = {ref for guide in cycle.chain.guides.values() for ref in guide.record.cards}
    for check in part.checks:
        try:
            bound = round_close._verification_ivs(
                report_preflight._guard(), check.text, check.path, part.guide.ref
            )
        except round_close.RoundCloseError as error:
            ref, _, said = untail(error)[0].removeprefix("resume: ").partition(" ")
            yield f"{ref}: it {said}"
            continue
        for ref, named in bound.items():
            # A carried IV keeps the binding of the report that emitted it.
            if named - cards and ref.startswith(f"{check.ref}#"):
                yield (
                    f"{ref}: it names {', '.join(sorted(named - cards))}, a card no "
                    "guide of this cycle holds"
                )


def miscorrected(cycle: Cycle, part: Segment) -> Iterator[str]:
    """What the readers of a measurement supplement refuse, and a correction whose card
    was clean or whose IV was decided when its attempt was made."""
    facts, contract = cycle.facts, round_close._phase_contract()
    order = [check.ref for check in cycle.chain.checks]
    corrected: dict[int, tuple[Any, ...]] = {}
    for report in (report for item in part.rounds for report in item.reports):
        fed = cycle.chain.standing.get(report.record.feedback or "", "none")
        try:
            rows = round_close.attempt_measurement_corrections(
                facts.clean, part.guide.ref, fed, report.text
            )
        except round_close.RoundCloseError as error:
            yield f"{report.path}: {untail(error)[0].removeprefix('resume: ')}"
            continue
        corrected[part.turns[report.ref]] = rows
        newest = {
            card: word
            for check in cycle.chain.checks[: [*order, fed].index(fed) + 1]
            for card, word in check.record.outcomes.items()
            if word != "not checked"
        }
        own = [
            row
            for row in rows
            if row.dependency_card is None and row.historical_closure is None
        ]
        yield from (
            f"{report.path}: {row.supplement} corrects the reader of {row.card}, which "
            f"{fed} left verified"
            for row in own
            if newest.get(row.card) == "verified"
        )
        yield from (
            f"{report.path}: {row.supplement} corrects a reader for {row.adjudication}, "
            "which a decision had closed"
            for row in own
            if decided_before(cycle, row.adjudication, report)
        )
    # A correction one verification checked stays checked when another reads the same
    # report; the supplement of a committed report cannot change unnamed.
    before: dict[frozenset[str], tuple[frozenset[str], frozenset[Any]]] = {}
    for check in part.checks:
        turn = max(
            (part.turns.get(ref, -1) for ref in check.record.reports), default=-1
        )
        rows = corrected.get(turn, ())
        try:
            same = frozenset(check.record.reports)
            seen, bound = before.get(same, (frozenset(), frozenset()))
            seen |= round_close._measurement_corrections_checked(check.text)
            bound |= checked_dependencies(check.text, rows)
            said = contract.measurement_check_violation(
                rows, check.record.outcomes, seen, bound
            )
            if not said:
                before[same] = seen, bound
        except ValueError as error:
            said = untail(error)[0].removeprefix("resume: ")
        if said:
            yield f"{check.path}: {said}"


def decided_before(cycle: Cycle, ref: str, report: Document) -> bool:
    """Whether a decision on ``ref`` was committed before ``report`` was."""
    history = cycle.facts.history
    made = history[report.ref][0].commit
    return any(
        first.commit != made and cycle.facts.ancestor(first.commit, made)
        for path, _ in cycle.decided.get(cycle.finding(ref), ())
        for first in history.get(canonical_ref(path), ())[:1]
    )


def refused_here(cycle: Cycle, unsaid: list[str]) -> Iterator[str]:
    """What the guard refuses in a document that states a fact of this cycle, or that
    rules on a report nobody holds: whose that was, HEAD no longer says. A bare ID
    closes nothing; where nothing else ties its document to this cycle it is said."""
    held = cycle.facts.documents
    roots = {ref for ref in cycle.opened if ref.partition("#")[0] in cycle.roots}
    numbers = {ref.rpartition("#")[2] for ref in cycle.carded | roots}
    for ref, errors in cycle.facts.refused.items():
        document = held.get(ref)
        ruled = document.ruled_on if document else frozenset()
        if (
            document is None
            or concerns(cycle, document, "/operator-decisions-" in ref)
            or any("#" in on and on.partition("#")[0] not in held for on in ruled)
        ):
            for error in errors:
                yield f"{error}; restore what it names, or the row as it was committed"
        elif numbers & ruled:
            unsaid += [
                f"{error}; it closes no finding of this cycle" for error in errors
            ]


def concerns(cycle: Cycle, document: Document, register: bool = False) -> bool:
    """Whether a document states a fact of this cycle; a refused ``register`` does
    whatever its heading."""
    record, own = document.record, cycle.own
    return bool(
        document.ref in own
        or document.guides & cycle.chain.guides.keys()
        or record.role in {VERIFICATION, IMPLEMENTATION, ADJUDICATION}
        and cycle.chain.guides.keys() & set(record.links)
        or record.role in {GUIDE, OUTCOME, ADJUDICATION}
        and record.package.get("Goal doc") in cycle.goals
        or record.role == OUTCOME
        and record.closing_report in own
        or any(
            ref in cycle.carded or ref.partition("#")[0] in own | cycle.goals
            for ref in (document.named if register else document.ruled_on)
        )
    )


def changed_facts(cycle: Cycle) -> list[str]:
    """R11: root sources and decisions about this cycle whose facts HEAD rewrote.

    The reports of the chain were compared when they were placed.
    """
    wrong: list[str] = []
    for ref, document in cycle.facts.documents.items():
        firsts = [first for _, first in cycle.facts.first_versions(ref)]
        if any(first is not document for first in firsts) and (
            ref in cycle.roots
            or any(
                first.record.decisions != document.record.decisions
                and concerns(cycle, first) | concerns(cycle, document)
                for first in firsts
            )
        ):
            _as_written(cycle.facts, document, wrong)
    return wrong


def closed_by_rewrite(cycle: Cycle) -> list[str]:
    """R11: findings of this cycle that a later version of another cycle's document
    closes. This cycle's own documents were compared already."""
    facts = cycle.facts
    firsts = {ref: facts.placing(ref)[0] for ref in facts.documents}
    moved = [
        ref
        for ref, held in facts.documents.items()
        if firsts[ref] is not held
        and not (concerns(cycle, firsts[ref]) or concerns(cycle, held))
    ]
    if not moved:
        return []
    documents = {**facts.documents, **{ref: firsts[ref] for ref in moved}}
    written = _analysis(
        facts.analysis, [document.artifact for document in documents.values()]
    )
    return [
        f"{ref}: open by first versions; closed by a later version of one of "
        + ", ".join(moved)
        for _, ref, _ in report_preflight._guard().open_findings(written)
        if cycle.owns(ref) and cycle.finding(ref) not in cycle.opened
    ]


def approvals(
    facts: Facts, package: Mapping[str, str], faults: list[str] | None = None
) -> Iterator[tuple[str, int, int]]:
    """The committed budget approvals of one package: their path, bound and window."""
    for path in sorted(facts.tree):
        text = (
            facts.text(path) if "decisions" in path and path.endswith(".md") else None
        )
        if text is None or "New round bound" not in text:
            continue
        try:
            yield (
                path,
                *round_close._budget_amendment(
                    facts.root, path, package, 0, 0, committed=facts.text
                ),
            )
        except round_close.RoundCloseError as error:
            goals = {
                canonical_ref(value.strip("`"))
                for value in round_close._visible_fields(text, "Goal doc")
            }
            if (
                faults is not None
                and package["Goal doc"] in goals
                and "approved" in round_close._visible_fields(text, "Status")
            ):
                faults.append(untail(error)[0])


def changed_budget(facts: Facts, package: Mapping[str, str]) -> list[str]:
    """R11: a budget line that changed with neither an approval nor its twin.

    The line is not compared with its first version: it is lawful when Goal and plan
    changed it in one commit, or when a committed approval names the new value.
    """
    labels = ("Round bound", "Stall window")
    moves: dict[str, tuple[str, str]] = {}
    for path in (package["Goal doc"], package["Parent cycle"]):
        for label in labels:
            lines = [
                (
                    change.commit,
                    " and ".join(round_close._visible_fields(document.text, label)),
                )
                for change in facts.history.get(path, ())
                if (document := facts.version(path, change.after)) is not None
            ]
            if lines and lines[0][1] != lines[-1][1]:
                at = next(
                    commit
                    for number, (commit, value) in reversed(list(enumerate(lines)))
                    if value == lines[-1][1] and lines[number - 1][1] != value
                )
                moves[f"{path}: {label}"] = (at, lines[-1][1])
    approved = {
        str(value) for _, *values in approvals(facts, package) for value in values
    }
    return [
        f"{line} became {value} in {at[:12]} with neither a committed approval nor the "
        "same change in Goal and plan"
        for line, (at, value) in moves.items()
        if value not in approved and list(moves.values()).count((at, value)) < 2
    ]


def goal_roots(facts: Facts, goal: str, wrong: list[str]) -> tuple[str, ...]:
    """The root sources of a Goal (R2). One an earlier version named and HEAD does not
    is named and stays owed; one added since only adds work."""
    named = [
        [*map(canonical_ref, round_close.source_field(text, "Source reports"))]
        for text in facts.texts(goal)
    ]
    now = named[-1] if named else []
    gone = dict.fromkeys(root for roots in named for root in roots if root not in now)
    wrong += [
        f"{goal}: its Source reports named {root} and no longer do" for root in gone
    ]
    return (*now, *gone)


def _plans(text: str, *, live: bool = False) -> list[str]:
    """Every value of a register's Cycle plan line: one is a plan, two are none.

    With ``live`` a document that is no ledger, or a terminal one, names no plan.
    """
    from tools import inner_redispatch

    visible = "\n".join(report_preflight._visible(text))
    header = visible.partition("\n## ")[0]
    if live and (
        re.search(r"^# .*\bledger\b", header, re.MULTILINE | re.IGNORECASE) is None
        or inner_redispatch.TERMINAL_MARKER.search(header)
        or re.match(r"# Review Cycle ledger\b", header)
        and round_close._visible_fields(header, "Final state")
    ):
        return []
    plans = round_close._visible_fields(header, "Cycle plan")
    plans = plans or round_close._visible_fields(visible, "Cycle plan")
    return [canonical_ref(plan.strip("`")) for plan in plans]


def _ledger(facts: Facts, parent: str, guides: Mapping[str, Document]) -> Ledger | None:
    """The live ledger: the one the caller names, else the newest that in any version
    named this plan and a guide of this package."""
    names, parent = _spellings(guides), canonical_ref(parent)

    def ours(text: str) -> bool:
        return (
            "**Cycle plan:**" in text
            and any(name in text for name in names)
            and parent in _plans(text, live=True)
        )

    paths = [facts.ledger] if facts.ledger else sorted(facts.tree)
    for path in sorted(paths, key=lambda path: -facts.order(canonical_ref(path))):
        if facts.ledger or any(map(ours, facts.texts(path))):
            text = facts.text(path) or ""
            found, plans = read_ledger(text, path), _plans(text)
            if plans == [parent]:
                return found
            said = f"{path}: its Cycle plan line must name {parent} once and names " + (
                " and ".join(plans) or "nothing"
            )
            return found._replace(faults=(said, *found.faults))
    return None


def named_stop(row: Mapping[str, str]) -> str | None:
    named = row.get("Terminator", "").strip("* `").lower()
    named = "round bound" if named == "bound" else named
    for reason in round_close._phase_contract().StopReason:
        if named.startswith(reason.value):
            return str(reason.value)
    return None


def stop_in_force(ledger: Ledger | None, window: int) -> str | None:
    """R14: the stop the newest live row names, or a stall across quiet rounds."""
    rows = ledger.rows if ledger is not None else ()
    if not rows:
        return None
    if named := named_stop(rows[-1]):
        return named
    legacy_quiet = 0
    counted: set[int] = set()
    for index in range(len(rows) - 1, 0, -1):
        row = rows[index]
        if "#" in row.get("exact left(n)", "") or "#" not in row.get(
            "exact target subset", ""
        ):
            break
        cell = row.get("Delivery round", "").removesuffix(" (bootstrap)")
        if not cell.isdecimal():
            legacy_quiet += 1
            continue
        number = int(cell)
        if not number or number in counted or row.get("Phase") == "implement":
            continue
        if named_stop(row) not in (None, "stall"):
            continue
        previous = rows[index - 1]
        if named_stop(previous) not in (None, "stall"):
            prior = previous.get("Delivery round", "").removesuffix(" (bootstrap)")
            if prior.isdecimal() and int(prior) == number:
                continue
        counted.add(number)
    return "stall" if len(counted) + legacy_quiet >= window else None


def crossed_stalls(
    cycle: Cycle, ledger: Ledger, window: int, reports: Sequence[Document]
) -> tuple[list[str], bool]:
    """A stall in committed history can be described after work crossed it: a guide
    or an attempt, not another verification of the same attempt."""
    facts = cycle.facts
    crossed, later_work = [], False
    still_stalled = False
    for length, row in enumerate(ledger.rows, 1):
        stalled = (
            stop_in_force(ledger._replace(rows=ledger.rows[:length]), window) == "stall"
        )
        if stalled and (not still_stalled or named_stop(row) == "stall"):
            try:
                written = round_close._row_commit(
                    facts.root,
                    facts.head,
                    ledger=ledger.path,
                    iteration=int(row["Iter"]),
                )
            except round_close.RoundCloseError:
                written = None
            later_work = bool(written) and any(
                commit != written and facts.ancestor(str(written), commit)
                for report in reports
                for commit, _ in facts.first_versions(report.ref)
            )
            if later_work:
                crossed.append(
                    f"{ledger.path}: work went on after the stall at O({row['Iter']})"
                )
        still_stalled = stalled
    return crossed, still_stalled and later_work


@dataclass(frozen=True, eq=False)
class State:
    """Everything the closing path says about one Goal package."""

    cycle: Cycle
    package: Mapping[str, str]
    cards: Cards
    ledger: Ledger | None
    stop: str | None
    target_ivs: frozenset[str]
    below_floor: frozenset[str]
    historical: frozenset[str]
    effects: tuple[tuple[Document, tuple[str, ...]], ...]
    open_targets: frozenset[str]
    unmeasured: tuple[tuple[str, str], ...]
    unread_effects: tuple[str, ...]
    criterion_outcome: str | None
    spent: int
    completed: int
    bound: int
    window: int
    budget_amendments: tuple[str, ...]
    owed: tuple[str, ...]
    contradictions: tuple[str, ...]
    gaps: tuple[str, ...]
    notes: tuple[str, ...]
    limitations: tuple[str, ...]
    decision_cards: dict[str, str]
    awaiting_decision: dict[str, str]

    @property
    def chain(self) -> Chain:
        return self.cycle.chain

    @property
    def guide(self) -> Document:
        return self.chain.segments[-1].guide

    @property
    def head(self) -> Document | None:
        return self.chain.head

    @property
    def settled(self) -> bool:
        """Nothing is missing; whether a stop is in force is another question."""
        return not (
            self.owed or self.contradictions or self.cards.dirty or self.open_targets
        )

    @property
    def complete(self) -> bool:
        return self.settled and self.stop is None

    @property
    def line(self) -> str:
        """The state in one line: complete, settled, or what is missing first."""
        if self.complete:
            return "; ".join(("complete", *self.gaps))
        if self.settled:
            return "; ".join((f"settled after a stop: {self.stop}", *self.gaps))
        said = [f"stopped: {self.stop}"] if self.stop else []
        if self.cards.dirty:
            said.append(f"{len(self.cards.dirty)} dirty")
        if self.target_ivs or self.historical:
            said.append(f"{len(self.target_ivs | self.historical)} open IV")
        if self.owed:
            said.append(f"{len(self.owed)} owed, first {self.owed[0]}")
        if self.contradictions:
            said.append("contradictions: " + "; ".join(self.contradictions))
        return "; ".join([*said, *self.gaps])

    @property
    def running(self) -> bool:
        """The newest attempt has no verification yet."""
        rounds = self.chain.segments[-1].rounds
        return bool(rounds) and rounds[-1].check is None and not rounds[-1].stopped

    @property
    def begun(self) -> bool:
        """The guide has a verification, or an act continues its newest attempt."""
        rounds = self.chain.segments[-1].rounds
        return self.head is not None or bool(rounds) and rounds[-1].stopped

    @cached_property
    def closing(self) -> tuple[Document, ...]:
        """The closing outcomes that count, in the order of the roots they measure."""
        roots = self.cycle.roots
        sources = {*roots, *(outcome.ref for outcome in self.cycle.outcomes)}
        return tuple(
            sorted(
                (
                    outcome
                    for outcome in self.cycle.outcomes
                    if outcome.ref not in self.cycle.refused
                    and outcome.record.mode == "closing"
                    and outcome.record.source_report in sources
                ),
                key=lambda outcome: [*roots, outcome.record.source_report].index(
                    outcome.record.source_report
                ),
            )
        )

    @cached_property
    def outcome_pending(self) -> tuple[str, ...]:
        owed = {root for root, _ in self.unmeasured} | set(
            self.cycle.unread_effect_roots
        )
        return tuple(
            root
            for root in self.cycle.roots
            if root in owed or root == self.criterion_outcome
        )

    @cached_property
    def due_outcome(self) -> tuple[str, Document] | None:
        """The source and exact measured head of the next closing outcome."""
        if (
            self.head is None
            or not measured_a_card(self.head)
            or self.contradictions
            or self.stop
            or self.dirty_work
            or self.running
            or self.awaiting_decision
        ):
            return None
        sources = (
            self.outcome_pending
            or ((self.criterion_outcome,) if self.criterion_outcome else ())
            or tuple(ref.rpartition("#")[0] for ref in self.unread_effects)
        )
        if sources and (head := _measured_head(self.cycle, sources[0])):
            return sources[0], head
        return None

    @cached_property
    def effect_pending(self) -> list[dict[str, Any]]:
        """Every reported effect nobody carded, or carded and not measured again."""
        origins = _effect_origins(self.cycle.outcomes)
        pending = []
        for outcome in self.cycle.outcomes:
            refs = [
                ref
                for name in outcome.record.findings
                if (ref := self.cycle.finding(f"{outcome.ref}#{name}"))
                in {*self.unread_effects, *(self.cycle.opened - self.cycle.carded)}
            ]
            if refs:
                pending.append(
                    {
                        "branch_origin": origins[outcome.ref],
                        "source_report": outcome.ref,
                        "refs": refs,
                    }
                )
        root_order = {root: index for index, root in enumerate(self.cycle.roots)}
        return sorted(
            pending,
            key=lambda batch: root_order.get(batch["branch_origin"], len(root_order)),
        )

    @cached_property
    def dirty_work(self) -> bool:
        return bool(
            self.cards.dirty
            or self.cards.unmeasured
            or self.target_ivs
            or self.historical
            or unpassed_checks(self.head)
        )

    @property
    def gated(self) -> bool:
        """A failed global check at the head that no resumption act continues."""
        head = self.head
        return bool(unpassed_checks(head)) and head.ref not in self.cycle.acts  # type: ignore[union-attr]

    @property
    def replan_due(self) -> bool:
        """Only a target-IV replan may follow: IVs are open and no card is dirty."""
        return bool(self.target_ivs or self.historical) and not (
            self.cards.dirty or self.cards.unmeasured or self.awaiting_decision
        )

    @property
    def dropped_ivs(self) -> frozenset[str]:
        """Open target IVs of an earlier verification that the head does not carry."""
        if self.head is None:
            return frozenset()
        carried = {self.cycle.finding(ref) for ref in self.head.record.carried}
        return frozenset(
            ref
            for ref in self.target_ivs - carried
            if ref.partition("#")[0] != self.head.ref
        )

    @cached_property
    def writer_cards(self) -> frozenset[str]:
        from tools import tier_honouring
        from tools.round_evidence import WRITERLESS_FILES, writer_cards

        known = self.guide.record.cards
        if not any(marker in self.guide.text for marker in WRITERLESS_FILES):
            return frozenset(known)
        planned = writer_cards(self.guide.text)
        return frozenset(
            card
            for card in known
            if tier_honouring.normalise_card(card.rpartition("#")[2]) in planned
        )

    @cached_property
    def repair_selection(self) -> tuple[str, ...]:
        """The cards the next attempt on this guide may take: the dirty ones, and
        those an earlier attempt left out of a plan it took in parts."""
        available = self.guide.record.cards.keys() - self.awaiting_decision.keys()
        active = self.active_act
        if active is not None and not active.kept:
            return tuple(
                sorted(
                    card
                    for card, sources in self.guide.record.cards.items()
                    if card in available - self.cards.verified
                    and not self.cycle.closed_by_decision(card, sources)
                )
            )
        if not self.begun or self.replan_due:
            return ()
        cards = self.guide.record.cards
        failing = (
            (self.cards.failing | self.cards.dirty) & cards.keys()
            if self.cards.dirty
            else frozenset()
        )
        answered = self.decision_cards.keys() - self.awaiting_decision.keys()
        return tuple(
            sorted(
                card
                for card in (
                    failing
                    | (answered - self.cards.verified)
                    | (self.cards.unmeasured & cards.keys())
                )
                & available
                if not self.cycle.closed_by_decision(card, cards[card])
            )
        )

    @property
    def repair_command(self) -> str | None:
        if self.head is None or not self.repair_selection:
            return None
        cards = ",".join(
            sorted(ref.rpartition("#")[2] for ref in self.repair_selection)
        )
        return f"/start-impl {self.guide.path} {cards} {self.head.path}"

    @property
    def attempt_selection(self) -> frozenset[str]:
        if self.begun:
            return frozenset(self.repair_selection)
        # A record-only replacement still needs its first pass to measure the IV.
        cards = self.guide.record.cards
        part = self.chain.segments[-1]
        closed = {
            card
            for card, sources in cards.items()
            if self.cycle.refused_unstarted(part, card, sources)
        }
        candidates = self.writer_cards or frozenset(cards)
        return candidates - self.awaiting_decision.keys() - closed

    @property
    def active_act(self) -> Act | None:
        for item in reversed(self.chain.segments[-1].rounds):
            if item.check is not None or not item.stopped:
                break
            for report in item.reports:
                if act := self.cycle.acts.get(report.ref):
                    return act
        return self.cycle.acts.get(self.head.ref) if self.head else None

    @property
    def feedback(self) -> str:
        part = self.chain.segments[-1]
        source = self.head or part.source
        return source.path if source is not None else "none"

    @property
    def gate_report(self) -> str:
        if self.gated and self.head:
            return self.head.path
        return next(
            (
                report.path
                for item in reversed(self.chain.segments[-1].rounds)
                if item.check is None
                for report in reversed(item.reports)
            ),
            self.feedback,
        )

    @cached_property
    def stranded(self) -> list[tuple[str, str, tuple[str, ...]]]:
        """Dirty cards no launch takes up: those of a guide a replan replaced, and those
        an attempt after a resumption act left out. Card, guide and findings each."""
        here, left = self.guide.record.cards.keys(), set[str]()
        for item in self.chain.segments[-1].rounds:
            tried = {card for report in item.reports for card in report.record.results}
            resumed = any(report.record.act for report in item.reports)
            left = (left | here if resumed and item.check else left) - tried
        return [
            (card, ref, guide.record.cards[card])
            for ref, guide in self.chain.guides.items()
            for card in sorted(self.cards.dirty & guide.record.cards.keys())
            if card not in here or card in left
        ]

    @property
    def phase(self) -> str:
        """Today's word for where the cycle stands."""
        phase = round_close._phase_contract().Phase
        if self.stop is not None:
            return str(phase.BLOCKED)
        if not self.begun:
            return str(phase.IMPLEMENT)
        if self.dirty_work:
            return str(phase.VERIFY_DIRTY)
        measured = any(
            self.cycle.measuring(str(outcome.record.source_report), self.head)
            for outcome in self.closing
        )
        if self.effects and not self.outcome_pending:
            return str(phase.EFFECT_PLAN)
        return str(phase.OUTCOME if measured else phase.VERIFY_CLEAN)

    @cached_property
    def inline_cards(self) -> tuple[dict[str, Any], ...]:
        """The inline repairs of partial cards no verification has read yet."""
        return tuple(item for item in self.inline_repairs if "card" in item)

    @cached_property
    def inline_repairs(self) -> tuple[dict[str, Any], ...]:
        """The inline repairs no verification has read yet, of partial cards and of
        findings, each with the verified cards whose writers changed one of its files.

        In a round that still waits for its first verification the repair is a part of
        the round: its verifier gets no narrow `scope`, and a finding asks no answer.
        """
        from tools import tier_honouring
        from tools.round_evidence import outside_ownership, plan_ownership

        if self.head is None:
            return ()
        facts, guide = self.cycle.facts, self.guide
        since = facts.history[self.head.ref][0].commit
        guard = report_preflight._guard()
        artifacts = facts.analysis.artifacts
        # The trailer alone proves nothing: a commit outside the bound is no repair,
        # and the launch then refuses its files as undeclared changes.
        found = [
            (commit, ref)
            for commit, ref in _inline_commits(facts, f"{since}..{facts.head}")
            if guard.inline_repair_refusal(facts.clean, artifacts, ref, commit) is None
        ]
        if not found:
            return ()
        name = tier_honouring.normalise_card
        cards = {name(card.rpartition("#")[2]): card for card in guide.record.cards}
        writers = [
            (
                plan_ownership(guide.text, agent.wave).get(agent.name, ()),
                set(map(name, agent.cards)),
            )
            for agent in tier_honouring.read_plan(guide.text)
        ]
        planned = facts.history[guide.ref][0].commit
        # What a repair of a finding worked for: the cards the finding's own row names.
        worked_for: dict[str, set[str]] = {}
        for commit, ref in found:
            if not _is_card(ref):
                row, _ = guard.finding_rows(facts.clean, artifacts, ref)
                worked_for.setdefault(commit, set()).update(
                    map(name, re.findall(r"IMPL-\d+", " ".join(row)))
                )
        repairs = []
        for commit, ref in found:
            kind = "card" if _is_card(ref) else "finding"
            files = _names(
                facts.root, "diff-tree", "--no-commit-id", "--no-renames", "-r", commit
            )
            # A plan and the commits before a move know the file by its older name.
            older = {
                known
                for path in files
                for known in _names(
                    facts.root, "log", "--format=", "--follow", commit, "--", path
                )
            }
            known_as = sorted({*files, *older})
            near = {
                other
                for paths, others in writers
                if len(outside_ownership(paths, known_as)) < len(known_as)
                for other in others
            }
            # A commit may leave its card's plan. One that names no card of this guide
            # may have worked for any, so every verified card is read again.
            messages = _git(
                facts.root,
                *("log", "-z", "--full-history", "--format=%H%n%B", commit),
                *("--not", f"{planned}^@", "--", *known_as),
            ).decode("utf-8", "replace")
            for entry in filter(None, messages.split("\0")):
                made, _, message = entry.partition("\n")
                if made in worked_for:
                    near |= worked_for[made]
                    continue
                listed = {
                    name(word) for word in re.findall(r"IMPL-\d+", message.upper())
                }
                near |= listed & cards.keys() or cards.keys()
            touched = {cards[other] for other in near & cards.keys()}
            clean = self.cards.verified - self.cards.failing
            item = {
                kind: ref,
                "commit": commit,
                "files": files,
                "also_check": sorted(touched & clean - {ref}),
            }
            if kind == "finding":  # its fix may be what an unfinished card waited for
                item["unfinished"] = sorted(touched & self.cards.dirty)
            if not self.running:
                item["scope"] = _INLINE_SCOPE.format(
                    commit=commit[:12], subject=_INLINE_SUBJECT[kind]
                )
            if kind == "card" or not self.running:
                item["answer"] = [
                    f"- **Lost behaviour {commit[:12]}:** what the old code did and "
                    "the new code no longer does, each with its evidence and "
                    "verdict, or `none` with what you compared",
                    f"- **Users of the change {commit[:12]}:** for "
                    "every changed value or function in backticks: who reads or "
                    "calls it, in any file, and the verified card that owns this "
                    "use, which then needs a verdict too; or `none` with the "
                    "search that found nobody",
                ]
            repairs.append(item)
        return tuple(repairs)

    @property
    def described(self) -> bool:
        """The newest ledger row already states this state's round and targets."""
        if self.ledger is None or not self.ledger.rows:
            return False
        cycle = self.cycle
        targets = {cycle.finding(ref) for ref in self.ledger.targets()}
        if self.head is None:  # a "no" to an unstarted card changes no measured state
            targets -= cycle.decided.keys()
        # An effect needs no row while another root is unread, nor before the first
        # verification of the guide that takes it up.
        part = self.chain.segments[-1]
        starting = part.effect is not None and not part.checks
        read = {
            outcome.ref
            for outcome in cycle.outcomes
            if starting
            or self.outcome_pending
            and any(outcome in cycle.measuring(root, self.head) for root in cycle.roots)
        }
        needed = {ref for ref in self.open_targets if ref.partition("#")[0] not in read}
        return (
            needed <= targets <= cycle.opened
            and self.ledger.spent(-1) >= self.ledger.spent(0) + self.completed
        )

    @property
    def observation_due(self) -> str:
        number = (
            int(self.ledger.rows[-1]["Iter"]) + 1
            if self.ledger and self.ledger.rows
            else 0
        )
        return (
            f"write O({number}): the newest ledger row does not describe this "
            "state yet; observe records it"
        )

    def next_step(self) -> tuple[str | None, str]:
        """The launch that is due, if one is, or the `budget` or `gate` act it waits
        for, and the next action in today's words."""
        bound = (
            f"BOUND: {self.spent}/{self.bound} rounds spent; "
            "no further attempt without an operator-approved budget"
        )
        if self.contradictions:
            return None, (
                "CONTRADICTIONS: "
                + "; ".join(self.contradictions)
                + "; resolve these contradictions before continuing"
            )
        if self.stop is not None:
            if self.settled:
                return None, f"settled after a stop: {self.stop}; nothing is owed"
            if self.stop == "round bound":
                return "budget", bound
            if self.stop == "global gate":
                return (
                    "gate",
                    "GLOBAL GATE: only an operator resumption act continues the cycle",
                )
            return None, (
                f"{self.stop.upper()}: the operator decides how the work goes on; "
                "no further attempt is admitted"
            )
        if self.complete:
            return None, (
                "cycle complete: clean verification chain and "
                + (
                    "achieved closing outcomes"
                    if self.closing
                    else "no closing outcome; nothing measured the product"
                )
            )
        if self.running:
            from tools import global_gate_resumption

            acts = [
                f"; `--global-gate-resumption {act}` continues it"
                for report in self.chain.segments[-1].rounds[-1].reports
                for act in global_gate_resumption.binding_acts(
                    self.cycle.facts.clean, report.path
                )
            ]
            waits = "the newest attempt waits for its independent verification"
            return None, waits + "".join(acts)
        if not self.described:
            return None, self.observation_due
        if self.gated:
            return "gate", (
                f"GLOBAL GATE: {self.gate_report}: "
                + "; ".join(unpassed_checks(self.head))
                + "; only an operator resumption act continues the cycle"
            )
        if self.head is not None and not measured_a_card(self.head):
            return None, (
                f"{self.head.path} measured no card, and no outcome can be read at it; "
                f"verify the newest attempt of {self.guide.path} again with /impl-verify"
            )
        repaired = {str(item["card"]) for item in self.inline_cards}
        if repaired and repaired >= {*self.repair_selection}:  # it spends no round
            report = self.chain.segments[-1].rounds[-1].reports[-1]
            also = sorted({c for item in self.inline_cards for c in item["also_check"]})
            return None, (
                f"{', '.join(sorted(repaired))}: repaired inline; its independent "
                f"verification is due: launch-verify --report {report.path} again at "
                "HEAD with the earlier launch's flags, which also checks "
                f"{', '.join(also) or 'no other card'}"
            )
        clean = self.head is not None and not self.dirty_work
        if self.spent >= self.bound and not (
            clean
            and (self.outcome_pending or self.unread_effects or self.criterion_outcome)
        ):
            return "budget", bound
        if not self.begun:
            part = self.chain.segments[-1]
            attempt = attempt_admission(self, self.guide.path, self.feedback)
            if attempt.reason is not None:
                reason = attempt.reason
                if part.source is not None:
                    reason = f"the next launch is refused: {round_close._without_commands(reason)}"
                return None, reason
            kind = (
                "admitted EFF replan"
                if part.effect is not None
                else "admitted target-IV replan"
                if part.source is not None
                else "admitted guide"
            )
            return "repair", f"{kind}: first attempt of the new guide"
        if effect_replan_batch(self) is not None:
            return "replan", (
                "plan the remaining emitted effects; success is not established"
            )
        if self.replan_due:
            if self.cycle.unread_effect_roots:
                return (
                    None,
                    "the original root outcomes are owed before continuing an effect",
                )
            if self.dropped_ivs:
                return None, (
                    f"{', '.join(sorted(self.dropped_ivs))}: open, and {self.head.path} "  # type: ignore[union-attr]
                    "neither carries nor resolves it, so no replan of it is admitted; "
                    "an operator decision row closes it"
                )
            return "replan", (
                "target-IV replan required: commit a new guide sourcing this "
                "verification head, then prepare its first wave (resume with --guide "
                "<it> and this --verification reads its admission); package-preflight "
                "is new-package intake only"
            )
        if self.stranded:
            return None, "; ".join(
                f"{card} is dirty and no launch takes it up on "
                f"{self.chain.guides[guide].path}: commit an operator decision row on "
                f"{', '.join(refs)}, `landed` where the work is done, else `rejected`"
                for card, guide, refs in self.stranded
            )
        if self.repair_selection or self.active_act:
            attempt = attempt_admission(self, self.guide.path, self.feedback)
            if attempt.reason is not None:
                return None, attempt.reason
            return "repair", (
                "same-guide selective repair; validate any measurement-correction "
                "supplement before admitting the attempt"
            )
        if self.awaiting_decision:
            return None, WAITING
        if self.dirty_work:
            return None, "the entries of `owed` are not work a launch can take up yet"
        if self.outcome_pending and self.due_outcome:
            source, head = self.due_outcome
            return "outcome", (
                "after the committed post-verification O(n) observation, launch "
                f"/outcome-review {source} {head.path} with wave_driver.py launch-outcome --collection "
                "<each close-round collect.json of --guide's own waves> --collection "
                "<launch-verify collect-final.json>"
            )
        if self.unread_effects or self.criterion_outcome:
            return "effect", (
                "fresh independent closing outcome required for the verified effect "
                "branch"
            )
        return None, "the entries of `owed` need a card or an operator decision"

    def summary(self) -> dict[str, Any]:
        """The state under the keys `resume` prints."""
        facts, rows = self.cycle.facts, self.ledger.rows if self.ledger else ()
        baseline = self.ledger.spent(0) if self.ledger else 0
        newest = int(rows[-1]["Iter"]) if rows else 0
        number = baseline
        guides = []
        for part in self.chain.segments:
            rounds = []
            for check in part.checks:
                opens = any(item.check is check for item in part.rounds)
                number += opens
                rounds.append(number)
            number += sum(item.stopped for item in part.rounds)
            guides.append(
                {
                    "guide": part.guide.path,
                    "source_verification": part.source and part.source.path,
                    **({"source_outcome": part.effect.path} if part.effect else {}),
                    "head": part.checks[-1].path if part.checks else None,
                    "rounds": rounds,
                }
            )
        reports = [
            (report.path, report.text)
            for item in self.chain.rounds
            for report in item.reports
        ]
        cards = self.guide.record.cards
        spendable = self.spent < self.bound and not (
            self.stop or self.gated or self.contradictions
        )
        if spendable and (
            self.awaiting_decision
            or self.stranded
            or self.replan_due
            or (self.active_act and self.active_act.kept and not self.repair_selection)
        ):
            spendable = self.next_step()[0] is not None
        return {
            "schema": "round-close-resume-v1",
            "guide": self.guide.path,
            "phase": self.phase,
            "stop_reason": self.stop,
            "verification_head": self.head and self.head.path,
            "guide_chain": guides,
            "verified": sorted(self.cards.verified & cards.keys()),
            "dirty": sorted(self.cards.dirty),
            "repair_selection": list(self.repair_selection),
            "repair_invocation": None,
            "open_target_ivs": sorted(self.target_ivs),
            "open_below_floor_ivs": sorted(self.below_floor),
            "open_historical_ivs": sorted(self.historical),
            "historical_iv_copies": dict(
                sorted(facts.analysis.finding_aliases.items())
            ),
            "closed_after_stop": {
                ref: canonical_ref(self.cycle.decided[ref][0][0])
                for ref in sorted(self.ledger.targets() if self.ledger else ())
                if self.stop is not None and ref in self.cycle.decided
            },
            "outcome_pending": list(self.outcome_pending),
            "effect_pending": self.effect_pending,
            "replayed_outcomes": [outcome.path for outcome in self.closing],
            "unadmitted_writer": round_close._unadmitted_writer_deviation_records(
                reports
            ),
            "global_gate_resumptions": [
                {
                    "kind": act.kind,
                    "decision": act.decision,
                    "blocked_report": act.report,
                    **(
                        {}
                        if act.report
                        else {
                            "blocked_implementation": act.stopped,
                            "terminal_ledger": act.ledger,
                        }
                    ),
                }
                for act in self.cycle.acts.values()
            ],
            "recovery_feedback_is_semantic_verification": False,
            "ledger_iteration": newest,
            "raw_ledger_iteration": newest,
            "next_observation_iteration": newest + 1,
            "open_set_digest": round_close.open_set_digest(self.cycle.opened),
            "open_set_cardinality": len(self.cycle.opened),
            "historical_rounds": baseline,
            "completed_current_rounds": self.completed,
            "ledger_observed_spent_rounds": self.ledger.spent(-1) if self.ledger else 0,
            "spent_rounds": self.spent,
            "round_bound": self.bound,
            "stall_window": self.window,
            "budget_amendments": list(self.budget_amendments),
            "budget_state": "available" if self.spent < self.bound else "exhausted",
            "next_attempt": self.spent + 1 if spendable else None,
            "open_counts": {
                prefix: sum(f"#{prefix}-" in ref for ref in self.cycle.opened)
                for prefix in ("OP", "IV", "EFF")
            },
            "open_outside_cycle": sorted(
                ref for ref in self.cycle.opened if not self.cycle.owns(ref)
            ),
            "cycle_complete": self.complete,
            "owed": list(self.owed),
            "contradictions": list(self.contradictions),
            "gaps": list(self.gaps),
            **(
                {"awaiting_decision": self.awaiting_decision}
                if self.decision_cards
                else {}
            ),
            "launch_admitted": False,
        }


class Admission(NamedTuple):
    cards: frozenset[str]
    round: int
    reason: str | None


# An approved row may record that the operator puts the question off, after the letter of
# the choice. In doubt the card waits: `WAITING` says what answers it.
PUT_OFF = re.compile(
    r"(?:D\d+-[A-Z]\W+)?(?:no\b\W*)?"
    r"(?:defer(?:red)?|postponed?|undecided|pending|tbd|later|wait|not (?:yet|now))\b",
    re.IGNORECASE,
)
# A plan says so where the card grammar wants the field beside a narrowing. A question
# mark asks, unless the field goes on with the recorded "Answer:".
NOTHING_ASKED = re.compile(
    r"(?:none\b(?!\s+of\b)|(?:already\s+)?(?:answered|resolved)\b)"
    rf"(?:.*\bAnswer:(?!\W*(?:{PUT_OFF.pattern})))?[^?]*$",
    re.IGNORECASE,
)
BARE_CARD = re.compile(r"(?<![#\w-])IMPL-\d+\b")
WAITING = (
    "a card is waiting for an operator decision; an `approved` row of `| Decision | "
    "Question | Answer | Approved scope | Operator | Status |` in "
    "docs/audits/operator-decisions-<YYYYMMDD-HHMM>.md answers it when its Question names "
    "this card alone, or names it and repeats the plan's question"
)


def decision_cards(facts: Facts, guide: Document) -> dict[str, str]:
    from tools import critical_paths, tier_honouring

    first = next(
        (
            version
            for change in facts.history.get(guide.ref, ())
            if (version := facts.version(guide.ref, change.after)) is not None
        ),
        guide,
    )
    questions = {
        tier_honouring.normalise_card(card): question
        for card, body in critical_paths.card_blocks(first.text)
        for question in critical_paths._field_values(
            body, critical_paths.DECISION_FIELD
        )
        if question and not NOTHING_ASKED.match(question)
    }
    return {
        card: questions[name]
        for card in guide.record.cards
        if (name := tier_honouring.normalise_card(card.rpartition("#")[2])) in questions
    }


def unfinished_questions(
    cycle: Cycle, cards: Cards, guide: Document, questions: Mapping[str, str]
) -> dict[str, str]:
    """Keep waiting work open without reopening an accepted verdict or decision."""
    return {
        card: question
        for card, question in questions.items()
        if card not in cards.verified
        and not cycle.closed_by_decision(card, guide.record.cards[card])
    }


def awaiting_decision(facts: Facts, questions: Mapping[str, str]) -> dict[str, str]:
    from tools import tier_honouring

    if not questions:
        return {}

    def key(ref: str) -> tuple[str, str]:
        path, _, name = canonical_ref(ref).rpartition("#")
        return path, tier_honouring.normalise_card(name)

    plans = {key(card)[0] for card in questions}
    rows = []
    for path in facts.tree:
        if "/operator-decisions-" not in path or not path.endswith(".md"):
            continue
        register = facts.text(path) or ""
        # A bare `IMPL-2` is a card of the one guide the register names.
        guides = {
            ref
            for ref in map(canonical_ref, OPENED.findall(register))
            if ref in facts.documents and facts.documents[ref].artifact.cards
        }
        for row in _table(
            report_preflight._visible(register), "| Decision | Question | Answer |"
        ):
            if len(row) != 6 or not row[2] or row[5] != "approved":
                continue
            if PUT_OFF.match(row[2].strip("\"“”'` ")):
                continue
            asked, scope = (
                {key(ref) for ref in _refs(row[cell]) if "#IMPL-" in ref}
                or {
                    (guide, tier_honouring.normalise_card(name))
                    for guide in guides
                    if len(guides) == 1
                    for name in BARE_CARD.findall(row[cell])
                }
                for cell in (1, 3)
            )
            rows.append((" ".join(row[1].split()), asked, scope, bool(guides & plans)))

    def answers(
        row: tuple[str, set[Any], set[Any], bool], card: str, words: str
    ) -> bool:
        """The row asks this plan's question, or about this card alone, and its scope,
        where it names cards, holds the card."""
        text, asked, scope, register = row
        words = " ".join(words.partition("?")[0].split())
        name = key(card)
        if scope and name not in scope:
            return False
        ours = name in asked | scope or not asked | scope and register
        return (
            ours and words in text or asked == {name} or not asked and scope == {name}
        )

    return {
        card: question
        for card, question in questions.items()
        if not any(answers(row, card, question) for row in rows)
    }


def attempt_scope(
    state: State,
    cards: frozenset[str] | None,
    *,
    wave: bool,
    parked: frozenset[str] = frozenset(),
    admitted: frozenset[str] | None = None,
) -> tuple[frozenset[str], str | None]:
    available = state.attempt_selection - parked
    # A card with a question may join late; one an attempt already took may not leave,
    # unless its answer came after this attempt was ``admitted`` without it.
    taken = {
        card
        for item in state.chain.segments[-1].rounds
        for report in item.reports
        for card in report.record.results
        if admitted is None or card in admitted
    }
    required = (available & state.writer_cards) - (state.decision_cards.keys() - taken)
    if state.begun:
        required -= state.cards.unmeasured
    known = state.guide.record.cards.keys()
    writerless = known - state.writer_cards - parked
    selected = available if cards is None else cards
    if waiting := selected & state.awaiting_decision.keys():
        return required, "; ".join(
            f"{card}: waiting for a decision: {state.awaiting_decision[card]}"
            for card in sorted(waiting)
        )
    if not available and state.begun:
        if state.active_act and state.active_act.kept:
            return (
                required,
                "GLOBAL GATE: the act keeps the card verdicts; no dirty cards to repair",
            )
        if state.awaiting_decision:
            return required, WAITING
        return required, "no dirty cards are available for repair"
    if (selected | parked) - known:
        return required, "repair cards contain duplicates or unknown guide cards"
    outside = selected - available - writerless
    # A first attempt may take a large plan in parts: what it leaves out stays owed.
    if not wave and (state.begun and required - selected or outside):
        return required, (
            "implementation attempt must equal the repair selection; "
            f"expected {sorted(required)}, got {sorted(selected)}"
        )
    if outside:
        return required, (
            f"cards outside the repair selection {sorted(available)}: {sorted(outside)}"
        )
    if not selected:
        reason = (
            WAITING
            if state.awaiting_decision
            else "repair cards contain duplicates or unknown guide cards"
        )
        return required, reason
    return available, None


def attempt_admission(
    state: State,
    guide: str,
    feedback: str,
    cards: frozenset[str] | None = None,
    *,
    wave: bool = False,
    parked: frozenset[str] = frozenset(),
    continuing: frozenset[str] | None = None,
    admitted: frozenset[str] | None = None,
) -> Admission:
    """Admit an exact attempt or one wave of it, from the same state as resume."""
    selected, reason = attempt_scope(
        state, cards, wave=wave, parked=parked, admitted=admitted
    )
    latest = state.ledger.rows[-1] if state.ledger and state.ledger.rows else {}
    known_guides = {state.guide.ref}
    if state.head is None and len(state.chain.segments) > 1:
        known_guides.add(state.chain.segments[-2].guide.ref)
    if state.contradictions:
        reason = "contradictions: " + "; ".join(state.contradictions)
    elif state.stop is not None:
        reason = state.stop.upper()
    elif state.gated:
        reason = "GLOBAL GATE"
    elif canonical_ref(guide) != state.guide.ref:
        reason = f"cycle now belongs to {state.guide.path}"
    elif canonical_ref(feedback) != canonical_ref(state.feedback):
        reason = f"the exact verification feedback is {state.feedback}"
    elif continuing is not None:
        return Admission(selected, state.spent, None if cards == continuing else reason)
    elif state.running:
        reason = "an implementation attempt is already admitted; run /impl-verify"
    elif state.spent >= state.bound:
        reason = "BOUND"
    elif not state.described:
        reason = state.observation_due
    elif canonical_ref(latest.get("Current guide", "").strip("`")) not in known_guides:
        reason = "the newest ledger row names another guide"
    elif not state.begun and state.guide.ref != state.package["First guide"]:
        before = replan_predecessor(
            state.cycle.facts, state.guide, state.budget_amendments
        )
        replan = replan_refusal(before, state.guide)
        if replan and state.chain.segments[-1].effect:
            replan = (
                f"resume: effect replan {state.guide.path}: {replan}; {next_step()}"
            )
        reason = replan or reason
    elif state.begun and state.replan_due and not state.active_act:
        reason = "an open target IV requires its replanned guide before another implementation attempt"
    elif state.active_act and parked:
        reason = "global-gate resumption must re-evidence every unverified card"
    return Admission(selected, state.spent + 1, reason)


def verification_admission(state: State, guide: str, report: str) -> Admission:
    """Verify the newest attempt, including a remeasurement of dirty cards."""
    rounds = state.chain.segments[-1].rounds
    latest = max(
        rounds[-1].reports if rounds else (),
        key=lambda report: state.cycle.facts.order(report.ref),
        default=None,
    )
    cards = frozenset(latest.record.results) if latest else frozenset()
    reason = None
    if canonical_ref(guide) != state.guide.ref:
        reason = f"cycle now belongs to {state.guide.path}"
    elif latest is None:
        reason = "verification needs an implementation report"
    elif latest.ref != canonical_ref(report):
        reason = f"verify the latest implementation report: {latest.path}"
    elif state.gated or state.stop == "global gate":
        reason = "GLOBAL GATE: only an operator resumption act continues the cycle"
    elif state.replan_due:
        reason = (
            "an open target IV requires its replanned guide before another verification"
        )
    elif (
        not state.running
        and not (state.cards.dirty | state.cards.unmeasured) & cards
        and not state.inline_repairs
    ):
        reason = "verification is not due for this attempt"
    elif latest.record.supplement:
        cycle = state.cycle
        feedback = cycle.chain.standing.get(latest.record.feedback or "", "none")
        try:
            round_close.attempt_measurement_corrections(
                cycle.facts.clean, state.guide.ref, feedback, latest.text
            )
        except round_close.RoundCloseError as error:
            reason = untail(error)[0]
    return Admission(cards, state.spent, reason)


def _all_rejected(
    facts: Facts,
    decided: Mapping[str, list[tuple[str, str]]],
    sources: Iterable[str],
) -> bool:
    """Whether the operator rejected every finding a card cites."""
    refs = [str(facts.analysis.canonical_finding(source)) for source in sources]
    return bool(refs) and all(
        any(word == "rejected" for _, word in decided.get(ref, ())) for ref in refs
    )


def _names(root: Path, *arguments: str) -> list[str]:
    """The paths one Git command prints with `--name-only -z`."""
    shown = _git(root, *arguments[:1], "--name-only", "-z", *arguments[1:])
    return [_name(path) for path in shown.split(b"\0") if path]


#: What the verifier of one repair does. Measured on the same repair: a shorter list of
#: cards alone saved nothing, because the round's whole diff was read and probed again.
_INLINE_SCOPE = (
    "This judges one small commit, not the round again; the previous report stands. The "
    "whole gate and both answers stay in full. Read the diff of {commit}^..{commit}: list "
    "every function and value it changed, or calls another way, and search all files for "
    "who uses each, also through stored data. {subject}. Each card of `also_check` "
    "that the change reaches, and each other card you name as a user: read its DoD and what the implementation report and the "
    "previous report measured for it; compare its old and new behaviour where it uses the "
    "change, run its own tests, and repeat every measurement the change can move (a count "
    "of queries or calls, a time, a size), beside the recorded value. Every other card of "
    "`also_check`: `verified` with one sentence of evidence that the change does not reach "
    "it, and no probe, falsifiability row, class control, effect reading or section, "
    "unless the draft check asks for one; `not checked` is refused. Of the previous report "
    "read the open findings and the sections of the cards the change reaches, no others. "
    "Step 3 and the review evidence cover {commit}^..{commit} only; no coverage run."
)

_INLINE_SUBJECT = {
    "card": "`card`: Step 2 in full, with one probe that undoes the repair",
    "finding": "`finding`: repeat its reading before and after the commit, with one "
    "probe that undoes the repair. Each card of `unfinished`: Step 2 in full",
}


def _is_card(ref: str) -> bool:
    return bool(report_preflight._guard().CARD_ID.fullmatch(ref.rpartition("#")[2]))


def _inline_commits(facts: Facts, span: str) -> list[tuple[str, str]]:
    """Each commit of ``span`` with an `Inline-repair:` trailer, and what it names."""
    guard = report_preflight._guard()
    shown = _git(
        facts.root,
        *("log", "-z", "--reverse", f"--grep=^{guard.INLINE_REPAIR_TRAILER}:"),
        *(guard.INLINE_REPAIR_FORMAT, span),
    )
    carried = guard._inline_repair_trailers(shown.decode("utf-8", "replace"))
    return [(commit, ref) for commit, refs in carried.items() for ref in sorted(refs)]


def inline_card_refusal(state: State, card: str) -> str | None:
    """Why the rest of ``card`` may not be repaired in place, or ``None``."""
    word = next(
        (
            said
            for check in reversed(state.chain.checks)
            if (said := check.record.outcomes.get(card, "not checked")) != "not checked"
        ),
        "not checked",
    )
    if card not in state.repair_selection or word != "partial":
        return f"its newest verdict is {word}, and only a `partial` card of the repair selection has a rest to repair"
    if blocked := (state.contradictions or state.stop or state.gated or state.running):
        return f"the cycle does not wait for this repair: {blocked}"
    planned = state.cycle.facts.history[state.guide.ref][0].commit
    done = _inline_commits(state.cycle.facts, f"{planned}..{state.cycle.facts.head}")
    if earlier := [commit for commit, ref in done if ref == card]:
        return f"{earlier[0][:12]} already repaired it in place once"
    report = state.chain.segments[-1].rounds[-1].reports[-1]
    if card not in report.record.results:
        return (
            f"{report.path} does not attempt it, so no verification can read it again"
        )
    return verification_admission(state, state.guide.path, report.path).reason


def fold(
    facts: Facts,
    goal: str,
    *,
    amendments: Sequence[str] | None = None,
    act: str | None = None,
) -> State:
    """The state of the package whose guides name ``goal`` as their Goal doc."""
    from tools import global_gate_resumption

    goal = canonical_ref(goal)
    name = PurePosixPath(goal).name
    guides = package_guides(facts, goal)
    faulty = [guide for guide in guides.values() if guide.fault]
    if not guides:
        raise round_close.RoundCloseError(
            f"state: HEAD holds no guide that names {goal} as its Goal doc"
            f"; {next_step()}"
        )
    links = chain(facts, guides, act)
    decided = round_close._decisions_by_identity(facts.analysis)

    def declined(part: Segment) -> bool:
        """The operator rejected every card of a guide nobody attempted."""
        return not part.rounds and all(
            _all_rejected(facts, decided, sources)
            for sources in part.guide.record.cards.values()
        )

    # A declined replan leaves the cycle where its predecessor ended.
    while len(links.segments) > 1 and declined(links.segments[-1]):
        del guides[links.segments[-1].guide.ref]
        links = chain(facts, guides, act)
    wrong = [f"{guide.path}: cannot be read: {guide.fault}" for guide in faulty]
    wrong += links.faults
    wrong += [
        f"{document.path}: it has an ambiguous role or guide"
        for document in facts.documents.values()
        if (owners := document.ambiguous_report) and owners & guides.keys()
    ]
    first = links.segments[0].guide
    package = {
        "Goal doc": goal,
        "First guide": first.ref,
        "Parent cycle": "none — standalone goal",
        **first.record.package,
    }
    roots = goal_roots(facts, goal, wrong)
    bound, window = 0, 0
    try:
        package = round_close._resume_package_tuple(first.text)
        _, _, bound, window = round_close._resume_budget(
            facts.root, package, (), committed=facts.text
        )
    except round_close.RoundCloseError as error:
        wrong.append(f"{goal}: {untail(error)[0]}")
    approved = [*approvals(facts, package, wrong if amendments is None else None)]
    if amendments is None:
        # One approval follows another; a later one that lowers the bound is refused,
        # and one that repeats it changes nothing.
        amendments, last = [], bound
        for _, value, path in sorted(
            (facts.order(canonical_ref(path)), value, path)
            for path, value, _ in approved
            if value > bound
        ):
            if value != last:
                amendments.append(path)
            last = value
    for path in amendments:
        try:
            bound, window = round_close._budget_amendment(
                facts.root, path, package, bound, window, committed=facts.text
            )
        except round_close.RoundCloseError as error:
            wrong.append(untail(error)[0])
    parent = package["Parent cycle"]
    ledger = _ledger(facts, parent, guides)
    newest = links.segments[-1].rounds[-1:]
    live = [links.head.ref] if links.head and unpassed_checks(links.head) else []
    if newest and newest[0].check is None:
        live.extend(report.ref for report in newest[0].reports[-1:])
    # An act nobody can read is named only while no readable one binds the stop.
    candidates = [
        ref
        for stopped in live
        for ref in global_gate_resumption.binding_acts(facts.clean, stopped)
    ] or [
        ref
        for stopped in live
        for ref in global_gate_resumption.candidate_acts(facts.clean, stopped)[:1]
    ]
    act = canonical_ref(act) if act else None
    if act is not None and any(
        report.record.act == act for item in links.rounds for report in item.reports
    ):
        act = None  # the resumed attempt's own report names it already
    if act is None and len(candidates) > 1:
        wrong.append("multiple Global-gate resumption acts: " + ", ".join(candidates))
    elif act is None and candidates:
        act = canonical_ref(candidates[0])
    if act is not None:
        before_act = len(wrong)
        try:
            current = global_gate_resumption.read(facts.clean, act)
            if current["round_bound"] > bound:  # a later approval may raise it
                wrong.append(f"{act}: its round bound exceeds {bound}")
            if current["guide"] != links.segments[-1].guide.ref:
                wrong.append(
                    f"{act}: its guide differs from {links.segments[-1].guide.path}"
                )
            if (current["report"] or current["implementation_report"]) not in live:
                wrong.append(f"{act}: it names no active global gate")
            elif not any(
                current["implementation_order"] == number
                and (
                    bool(item.check and item.check.ref == current["report"])
                    if current["report"]
                    else current["implementation_report"]
                    in {report.ref for report in item.reports}
                    and item.feedback == current["feedback"]
                )
                for number, item in enumerate(
                    links.rounds, start=(ledger.spent(0) if ledger else 0) + 1
                )
            ):
                wrong.append(
                    f"{act}: its order or feedback differs from the blocked attempt"
                )
        except round_close.RoundCloseError as error:
            wrong.append(f"{act}: {untail(error)[0]}")
        if len(wrong) == before_act:
            links = chain(facts, guides, act)
        else:
            act = None
    parent_name = PurePosixPath(parent).name
    parent_findings = (
        frozenset(
            facts.analysis.canonical_finding(f"{report.ref}#{name}")
            for report in facts.documents.values()
            if report.artifact.active
            and any(
                name.startswith(("IV-", "EFF-")) for name in report.artifact.findings
            )
            and parent_name in report.text
            and {
                canonical_ref(round_close._unquoted(value) or "")
                for value in round_close._visible_fields(report.text, "Parent cycle")
            }
            == {parent}
            for name in report.artifact.findings
            if name.startswith(("IV-", "EFF-"))
        )
        if facts.text(parent) is not None
        else frozenset()
    )
    checked = links.checks
    names = (name, *(PurePosixPath(ref).name for ref in (*links.standing, *roots)))
    found_outcomes = facts.placed(
        lambda document: (
            not document.artifact.cards
            and not document.guides
            and any(name in document.text for name in names)
            and document.record.role == OUTCOME
            and (
                document.record.closing_report in links.standing
                or document.record.package.get("Parent cycle", parent) == parent
                and (
                    document.record.package.get("Goal doc") == goal
                    # A root of this Goal, read at no report anybody finds.
                    or bool(document.record.findings or document.record.closing_report)
                    and document.record.source_report in roots
                    and document.record.closing_report not in facts.documents
                )
            )
        )
    )
    read_outcomes = [
        _as_written(facts, document, wrong)
        for document in sorted(
            found_outcomes.values(), key=lambda item: facts.order(item.ref)
        )
    ]
    outcomes = tuple(
        item
        for item in read_outcomes
        if item.artifact.active and item.record.role == OUTCOME
    )
    wrong += [
        f"{item.path}: an outcome of this cycle that cannot be read: {item.fault}"
        for item in read_outcomes
        if not item.artifact.active
    ]
    # A scoped outcome measures nothing, so nobody asks its admission (R15).
    asked = [item for item in outcomes if item.record.mode != "scoped"]
    refused, gaps = unadmitted(facts, [*checked, *asked])
    wrong += refused.values()
    reports = [report for item in links.rounds for report in item.reports]
    named = {item.act for item in links.rounds} | {
        report.record.act for report in (*checked, *reports)
    }
    unsaid: list[str] = []
    acts: dict[str, Act] = {}
    for ref in sorted({*named, act} - {None}):  # type: ignore[type-var]
        found, text = _act(facts, ref), facts.text(str(ref).rpartition("#")[0]) or ""
        if found is None or found != _act_in(text, str(ref)):
            wrong.append(
                f"{ref}: a report names this resumption act, and HEAD does not hold it "
                "as it was first written; restore it"
            )
            faults = []
        else:
            namers = [item for item in (*checked, *reports) if item.record.act == ref]
            faults = [*act_faults(facts, found, namers, unsaid)]
        wrong += [
            f"{ref}: this resumption act continues nothing: {said}" for said in faults
        ]
        if found is not None and not faults:
            blocked = found.report or found.stopped
            if blocked in acts:
                wrong.append(f"{ref}: duplicate resumption act for {blocked}")
            else:
                acts[blocked] = found
    wrong += [
        f"{item.check.path}: it and the implementation report it reads name different "
        "resumption acts"
        for item in links.rounds
        if item.check is not None
        and {item.check.record.act} != {report.record.act for report in item.reports}
        and item.reports
    ]
    cycle = Cycle(
        facts=facts,
        chain=links,
        roots=roots,
        floor=SEVERITIES.get(first.record.package.get("Severity floor", ""), 2),
        opened=frozenset(
            finding
            for _, finding, _ in report_preflight._guard().open_findings(facts.analysis)
        ),
        decided=decided,
        outcomes=outcomes,
        refused=frozenset(refused),
        acts=acts,
        promoted=frozenset(
            facts.analysis.canonical_finding(ref)
            for index in range(len(ledger.rows))
            for ref in ledger.targets(index)
        )
        if ledger is not None
        else frozenset(),
        parent_findings=parent_findings,
    )
    chained = (
        *links.guides.values(),
        *checked,
        *links.adjudications,
        *outcomes,
    )
    for part in links.segments:
        misstated(cycle, part, wrong, unsaid)
        wrong += [*misbound(cycle, part), *miscorrected(cycle, part)]
    wrong += [
        *misplaced(cycle),
        *changed_facts(cycle),
        *closed_by_rewrite(cycle),
        *lost_content(cycle, ledger, (*chained, *reports)),
        *changed_budget(facts, package),
    ]
    if ledger is not None:
        wrong += [*ledger.faults, *changed_rows(facts, ledger.path)]
        wrong += lost_observation(cycle, ledger) if ledger.rows else []
    if package["First guide"] not in guides:
        wrong.append(
            f"{package['First guide']}: the First guide of this package does not name "
            f"{goal} as its Goal doc"
        )
    wrong += [
        f"{root}: this source report of the Goal cannot be read at HEAD"
        for root in roots
        if root not in facts.documents or facts.documents[root].fault
    ] or ([] if roots else [f"{goal}: it names no Source reports"])
    told = "; ".join(wrong)
    wrong += [
        error
        for error in refused_here(cycle, unsaid)
        if error.partition(": ")[2].rpartition("; ")[0] not in told
    ]
    cards = card_states(cycle, unsaid)
    target_ivs, below_floor = open_ivs(cycle, cards)
    historical = frozenset(
        cycle.finding(f"{report.ref}#{name}")
        for report in links.adjudications
        for name in report.record.findings
    ) | {ref for ref in cycle.parent_findings if "#IV-" in ref}
    historical = (historical & cycle.opened) - cycle.carded - target_ivs - below_floor
    held_historical = held_low(cycle, cards, historical)
    historical -= held_historical
    below_floor |= held_historical
    effects = open_effects(cycle)
    open_targets = (
        cycle.opened & cycle.carded
        | target_ivs
        | historical
        | {ref for _, refs in effects for ref in refs}
    )
    unmeasured = unmeasured_findings(cycle)
    unread_effects = unmeasured_effects(cycle)
    unmet, criterion_outcome = goal_debt(cycle, goal)
    limits = report_preflight._guard().known_limitations(facts, links.guides)
    uncarded = [
        ref for ref in uncarded_findings(cycle) if ref not in open_targets | below_floor
    ]
    limitations = tuple(
        f"{ref}: known limitation in {limits[ref]}; the operator can restore it"
        for ref in uncarded
        if ref in limits
    ) + tuple(
        f"{ref}: known limitation in {rest.path}: {rest.rest}; the operator can restore it"
        for ref, rest in sorted(facts.analysis.narrowings.items())
        if rest.standing and ref in cycle.carded - cycle.opened - cycle.decided.keys()
    )
    uncarded = [ref for ref in uncarded if ref not in limits]
    low = [ref for ref in uncarded if cycle.rank(ref) > cycle.floor]
    head = links.head
    gated_outcomes = (
        head.record.outcomes
        if head and head.ref not in cycle.acts and unpassed_checks(head)
        else {}
    )
    owed = [
        *(
            f"{card}: "
            + (
                "its verification did not pass all global checks"
                if gated_outcomes.get(card, "not checked") != "not checked"
                else "no verification has measured it"
            )
            for card in sorted(cards.unmeasured)
        ),
        *(
            f"{ref}: it is open" + (f"; {unmet[ref]}" if ref in unmet else "")
            for ref in sorted(open_targets - target_ivs - historical)
        ),
        *(
            f"{ref}: {reason}; a new closing outcome must judge it"
            for ref, reason in unmet.items()
            if "#BC-" in ref
        ),
        *(f"{head.path}: {check}" for check in unpassed_checks(head) if head),
        *(
            [f"{head.path}: it measured no card; verify the newest attempt again"]
            if head is not None and not measured_a_card(head)
            else []
        ),
        *(
            f"{ref}: no closing outcome of {root} measures it"
            for root, ref in unmeasured
        ),
        *(
            f"{root}: no closing outcome measures this root at the original verification"
            for root in cycle.unread_effect_roots
            if root not in {source for source, _ in unmeasured}
        ),
        *(
            f"{ref}: no outcome measures it at the head its replan ended at"
            for ref in unread_effects
        ),
        *(
            f"{ref}: it is open at or above the severity floor, with no card and no decision"
            for ref in uncarded
            if ref not in low
        ),
    ]
    notes = [f"{ref}: open below the severity floor; it blocks nothing" for ref in low]
    notes += [
        f"{ref}: {reason}; an operator decision closed it"
        for ref, reason in unmet.items()
        if any(word == "rejected" for _, word in cycle.decided.get(ref, ()))
    ]
    owed += [
        f"{item.reports[-1].path}: no verification of this attempt is committed"
        for item in links.rounds
        if head is not None and item.check is None and not item.stopped
    ]
    if head is None and not declined(links.segments[-1]):
        owed.insert(
            0, f"{links.segments[-1].guide.path}: no verification of it is committed"
        )
    completed = sum(item.check is not None or item.stopped for item in links.rounds)
    baseline = ledger.spent(0) if ledger is not None else 0
    spent = max(ledger.spent(-1) if ledger is not None else 0, baseline + links.spent)
    continued = {item.feedback for item in links.rounds}
    continued |= {part.source.ref for part in links.segments if part.source}
    crossed = [
        f"{check.path}: {said}; a later attempt went on from it, and "
        + (
            f"no report names {', '.join(binding)}"
            if binding
            else "no report names an act"
        )
        for check in checked
        if check is not head
        and check.ref in continued - acts.keys()
        and unpassed_checks(check)
        for binding in [global_gate_resumption.binding_acts(facts.clean, check.path)]
        for said in unpassed_checks(check)
    ]
    allowed = max([bound, *(value for _, value, _ in approved)])
    if bound and allowed < spent:
        crossed.append(
            f"{goal}: {spent} rounds are spent; the Goal and the budget amendments this "
            f"command reads allow {allowed}; `resume --budget-amendment` takes another"
        )
    stall_window = window or round_close._phase_contract().GLOBAL_STALL_WINDOW
    stop = stop_in_force(ledger, stall_window)
    if ledger is not None:
        passed, past_latest = crossed_stalls(
            cycle, ledger, stall_window, (*links.guides.values(), *reports)
        )
        crossed.extend(passed)
        if past_latest:
            stop = None
    if (
        stop == "global gate"
        and act
        and any(item.decision == act for item in acts.values())
    ):
        stop = None
    if stop == "round bound" and amendments and spent < bound:
        stop = None
    current_guide = links.segments[-1].guide
    current_questions = decision_cards(facts, current_guide)
    waiting = {
        card: question
        for guide in links.guides.values()
        for card, question in awaiting_decision(
            facts,
            unfinished_questions(
                cycle,
                cards,
                guide,
                current_questions
                if guide.ref == current_guide.ref
                else decision_cards(facts, guide),
            ),
        ).items()
    }
    owed += [
        f"{card}: waiting for a decision: {question}"
        for card, question in waiting.items()
    ]
    return State(
        cycle=cycle,
        package=package,
        cards=cards._replace(dirty=cards.dirty.difference(waiting)),
        ledger=ledger,
        stop=stop,
        target_ivs=target_ivs,
        below_floor=below_floor,
        historical=historical,
        effects=tuple(effects),
        open_targets=open_targets,
        unmeasured=tuple(unmeasured),
        unread_effects=tuple(unread_effects),
        criterion_outcome=criterion_outcome,
        spent=spent,
        completed=completed,
        bound=bound,
        window=window,
        budget_amendments=tuple(amendments),
        owed=tuple(owed),
        contradictions=tuple(dict.fromkeys(wrong)),
        gaps=(*gaps, *links.unproven, *unsaid, *crossed, *unretained(facts, ledger)),
        notes=tuple(notes),
        limitations=limitations,
        decision_cards=current_questions,
        awaiting_decision={
            card: waiting[card] for card in current_questions if card in waiting
        },
    )


# --- the draft -----------------------------------------------------------------------


def effect_replan_batch(state: State) -> dict[str, Any] | None:
    """The next effect that can be planned from committed reports."""
    if (
        state.outcome_pending
        or state.cards.dirty
        or state.cards.unmeasured
        or state.target_ivs
        or unpassed_checks(state.head)
        or state.running
        or state.awaiting_decision
        or state.stop
        or state.unread_effects
        or not state.effect_pending
    ):
        return None
    batch = state.effect_pending[0]
    outcome = state.cycle.facts.documents[batch["source_report"]]
    source = outcome.record.source_report or ""
    if outcome not in state.cycle.measuring(
        source, head := _measured_head(state.cycle, source)
    ):
        return None
    # A historical IV waits only where its replan would move the head of this reading.
    return None if state.historical and head is not state.head else batch


def check_effect_replan(
    state: State, source: str, cards: Mapping[str, set[str]]
) -> str | None:
    batch = effect_replan_batch(state)
    if batch is None:
        return "effect guide requires the next queued branch"
    if source != batch["source_report"]:
        return (
            "effect replan guide must be rooted only in the first queued outcome report"
        )
    refs = set(batch["refs"])
    if any(not sources or sources - refs for sources in cards.values()):
        return "effect replan card sources may name only the first queued EFF refs"
    if set().union(*cards.values()) != refs:
        return "effect replan target-card sources must cover every queued EFF ref"
    return None


def replan_predecessor(
    facts: Facts, guide: Document, amendments: Sequence[str] | None
) -> State:
    """Read the cycle without the guide whose first admission is being checked."""
    # An unstarted guide of several Sources gives way to this one (`guide_chain`).
    aside = {
        ref: other
        for ref, other in facts.documents.items()
        if other.record.role == GUIDE
        and len(guide.record.sources) == 1
        and len(other.record.sources) > 1
        and other.record.package == guide.record.package
        and guide.record.sources[0] in other.record.sources
    }
    aside[guide.ref] = guide
    documents = {
        ref: document for ref, document in facts.documents.items() if ref not in aside
    }
    return fold(
        replace(facts, documents=documents, drafts=aside),
        guide.record.package["Goal doc"],
        amendments=amendments,
    )


def replan_refusal(state: State, guide: Document) -> str | None:
    """Check one proposed replacement against the state before its first attempt."""
    package = state.package
    if other := round_close._other_package(package, guide.record.package):
        return f"resume: guide {guide.path} names another {', '.join(other)} than {package['First guide']}; {next_step()}"
    if len(guide.record.sources) != 1:
        return (
            f"resume: replan guide {guide.ref} lists {len(guide.record.sources)} Sources; "
            "a replan guide in a Goal package names exactly one Source, its predecessor "
            "verification or closing outcome report; "
            + next_step(
                f"/impl-guide {canonical_ref(state.feedback)} {package['Severity floor']}"
            )
        )
    (source,) = guide.record.sources
    sources = {
        card: {state.cycle.finding(ref) for ref in refs}
        for card, refs in guide.record.cards.items()
    }
    origin = state.cycle.facts.documents.get(source)
    if state.bound and state.spent >= state.bound:
        return f"BOUND: {state.spent}/{state.bound} rounds spent; no further attempt without an operator-approved budget"
    if state.stop:
        return f"{state.stop.upper()}: no further attempt is admitted"
    if state.contradictions:
        return "contradictions: " + "; ".join(state.contradictions)
    if origin is not None and origin.record.mode == "closing":
        reason = check_effect_replan(state, source, sources)
        if reason is None and guide.ref in state.cycle.facts.history:
            cycle = state.cycle
            order = cycle.facts.order
            if order(source) >= order(guide.ref) or any(
                not any(
                    order(outcome.ref) < order(guide.ref)
                    for outcome in cycle.measuring(root, cycle.heads[0])
                )
                for root in cycle.roots
            ):
                reason = (
                    "closing outcomes/effect guide contradicts committed history order"
                )
        return reason
    if state.running or state.gated or not state.described:
        return state.next_step()[1]
    if state.head is None and canonical_ref(state.feedback) == source:
        ends = ", ".join(sorted((state.guide.path, guide.path)))
        return f"resume: the chain has more than one end: {ends}; {next_step()}"
    if state.head is None or source != state.head.ref:
        return "target IV guide sources must equal the exact dirty verification report"
    planned = set().union(*sources.values())
    permitted = {source, *(ref.partition("#")[0] for ref in state.historical)}
    carried = {state.cycle.finding(ref) for ref in state.head.record.carried}
    if any(ref.partition("#")[0] not in permitted for ref in planned - carried):
        return "target IV replan card sources must belong to its direct or typed transitive provenance reports"
    if state.cards.dirty:
        detail = "repair the dirty cards on the current guide before this target IV replan; still dirty: "
        detail += ", ".join(sorted(state.cards.dirty))
        return (
            f"resume: target-IV replan {guide.path} from {state.head.path}: "
            f"{detail}; {next_step(state.repair_command)}"
        )
    if not state.replan_due:
        return "target IV guide requires a dirty verification with emitted target IVs"
    if batch := effect_replan_batch(state):
        return (
            f"{', '.join(batch['refs'])}: this effect was read at {state.head.path} and "
            "comes first; a replan of the IV would move that head"
        )
    if state.cycle.unread_effect_roots:
        return "target IV replan requires closing outcomes for all original roots before continuing an effect"
    if carried - state.cycle.decided.keys() - state.below_floor != {
        ref for ref in state.target_ivs if ref.partition("#")[0] != source
    }:
        return (
            "target IV carry projection must equal the accepted original open IV refs"
        )
    current = {
        state.cycle.finding(ref)
        for refs in state.guide.record.cards.values()
        for ref in refs
    }
    for ref in sorted(state.historical & planned):
        try:
            original, card, _ = round_close.historical_target_iv(
                state.cycle.facts.clean, report_preflight._guard(), ref
            )
        except round_close.RoundCloseError as error:
            return str(error)
        if (
            original.partition("#")[0] not in state.cycle.roots
            or original in current
            or card in state.guide.record.cards
        ):
            return "historical target IV must preserve original Goal acceptance outside the current cards and sources"
    # What a later adjudication found is the next replan's.
    order = state.cycle.facts.order
    later = {
        ref
        for ref in state.historical
        if guide.ref in state.cycle.facts.history
        and order(ref.partition("#")[0]) > order(guide.ref)
    }
    retained = (state.target_ivs | state.historical) - later
    effects = {ref for _, refs in state.effects for ref in refs}
    if state.open_targets - effects - later != retained:
        return "a direct-only target-IV replan requires its IVs to be the only remaining target-open refs"
    if any(refs & state.historical and len(refs) != 1 for refs in sources.values()):
        return "a card sourcing a historical adjudication IV must name only that IV"
    if any(not refs or refs - retained for refs in sources.values()):
        return (
            "target IV replan card sources may name only current emitted target IV refs"
        )
    if planned != retained:
        route = f"/impl-guide {state.head.path} {package['Severity floor']} --goal"
        return (
            f"resume: target-IV replan {guide.path} from {state.head.path}: "
            "target IV replan target-card sources must cover every emitted target IV; "
            f"no card names {', '.join(sorted(retained - planned))}; {next_step(route)}"
        )
    return None


def _owed_by(state: State, source: str) -> list[str]:
    """R2, R3: what no committed closing outcome of one source measures."""
    if source in state.cycle.roots:
        return [ref for root, ref in state.unmeasured if root == source]
    return [ref for ref in state.unread_effects if ref.rpartition("#")[0] == source]


def _unmeasured(ref: str, source: str) -> str:
    return (
        f"{ref}: no closing outcome of {source} measures it; give it an `achieved` "
        "row, or name it in an EFF of one"
    )


def _measured_head(cycle: Cycle, source: str) -> Document | None:
    """R3: a root is measured before the first EFF replan, a carded EFF after its own."""
    if source in cycle.roots:
        return cycle.heads[0]
    if source not in {outcome.ref for outcome in cycle.outcomes}:
        return None
    stage, found = 0, cycle.chain.head
    for part in cycle.chain.segments:
        stage += part.effect is not None
        if any(
            cycle.finding(ref).rpartition("#")[0] == source
            for refs in part.guide.record.cards.values()
            for ref in refs
        ):
            found = cycle.heads[stage]
    return found


def _outcome_refusals(state: State, event: Document) -> Iterator[str]:
    """R1, R1a, R3: what a closing outcome still lacks or may not measure."""
    cycle, record = state.cycle, event.record
    source = record.source_report or ""
    if record.mode != "closing":
        yield from (
            f"{ref}: without a `**Mode:** closing` line this outcome measures "
            "nothing and the finding stays owed; add that line"
            for ref in _owed_by(state, source)
        )
        return
    head = _measured_head(cycle, source)
    if head is None:
        yield (
            f"{source}: no committed verification of this cycle measures it; name a "
            "root of the Goal or a reported effect, after its verification"
        )
    elif cycle.chain.standing.get(record.closing_report or "") != head.ref:
        yield (
            f"{source}: it is measured at {head.path}, not at "
            f"{record.closing_report}; name that one as the Closing report"
        )
    measured = {cycle.finding(ref) for ref in measured_findings(record)}
    yield from (
        _unmeasured(ref, source)
        for ref in _owed_by(state, source)
        if ref not in measured
    )
    rows = [
        (cycle.finding(ref), observable, classification)
        for ref, classification, observable in _measurements(
            report_preflight._visible(event.text)
        )
    ]
    if round_close.measured_classes(rows) is None:
        yield (
            f"{event.path}: a finding is measured twice by one observable; keep "
            "one row for each"
        )
    effects = {cycle.finding(ref) for refs in record.effects.values() for ref in refs}
    for ref in sorted({cycle.finding(ref) for ref in record.measured} | effects):
        if not cycle.owns(ref):
            yield (
                f"{ref}: a finding of a report outside this cycle; remove its row "
                "and its EFF"
            )
    for ref, classes in record.measured.items():
        if "" in classes:
            yield (
                f"{ref}: a measurement row with an empty cell shows no evidence; fill "
                "its class, observable, both values and Read how"
            )
        elif classes != {"achieved"} and cycle.finding(ref) not in effects:
            yield f"{ref}: a row that is not `achieved` needs an EFF that names it"
    judgments = criterion_judgments(event) or {}
    criteria = goal_criteria(cycle.facts, state.package["Goal doc"])
    if judgments and tuple(judgments) != criteria:
        yield "Business criteria must list exactly the Goal criteria in Goal order"
    criterion_refs = {**open_criterion_effects(cycle), **criterion_effects(event)}
    for name in criteria:
        word = judgments.get(name)
        if word not in {"met", "not met", "not measured"}:
            yield f"{name}: give the Goal criterion one judgment and its evidence"
        elif word != "met" and name not in criterion_refs:
            yield f"{name}: it is {word}; it needs an EFF that names it"


def _head_refusals(chain_: Chain, event: Document) -> Iterator[str]:
    """R10: a verification follows the one chain end; the first one of a replanned
    guide may name `none` or the verification it was planned from."""
    head, part = chain_.head, chain_.segments[-1]
    allowed: set[str | None] = {None, part.source.ref if part.source else None}
    if head is not None:
        retried = head.ref in round_close._retried_blocks(
            {head.path: head.text, event.path: event.text}
        )
        allowed = {head.record.previous if retried else head.ref}
    previous = event.record.previous
    stands = chain_.standing.get(previous, previous) if previous else None
    if (None if stands == "none" else stands) not in allowed or any(
        fault.startswith("the chain has more than one end") for fault in chain_.faults
    ):
        yield (
            f"{event.path}: the previous verification-chain head it names is "
            f"{previous or 'none'}; the chain ends at {head.ref if head else 'none'}"
            + "".join(f"; {fault}" for fault in chain_.faults)
        )


def _whole_answer(text: str, label: str) -> str:
    """One bold field with every line under it, up to the next field or heading."""
    lines = iter(report_preflight._visible(text))
    for line in lines:
        if line.lstrip("- ").startswith(f"**{label}:**"):
            rest = takewhile(lambda more: not _NEXT_FIELD.match(more), lines)
            return " ".join([line.partition(":**")[2], *rest]).strip()
    return ""


#: The two sets are fields too; any other list item belongs to the answer.
_NEXT_FIELD = re.compile(
    r"#{1,6}\s|(?:[-*]\s+)?\*\*[^*]+:\*\*|- (?:Attempted|Re-measured) set:"
)


def _verification_refusals(state: State, event: Document) -> Iterator[str]:
    """R5, R6, R10: the cards, open IVs, downgrades and head of a verification."""
    cycle, record = state.cycle, event.record
    yield from _head_refusals(cycle.chain, event)
    outcomes = {
        str(canonical_ref(card)): word for card, word in record.outcomes.items()
    }
    attempted = None
    if record.links and record.reports:
        if other := round_close._other_package(state.package, record.package):
            yield f"{event.path}: another Goal package: {', '.join(other)}"
        for report in sorted(record.reports & cycle.facts.documents.keys()):
            admitted = verification_admission(state, record.links[0], report)
            if admitted.reason:
                yield f"{event.path}: {admitted.reason}"
            elif not unpassed_checks(event):
                attempted = _attempted(cycle.chain.segments[-1], record.reports)
    yield from report_preflight.remeasurement_declaration_errors(
        report_preflight._visible(event.text), event.artifact
    )
    for ref in (*record.links, *sorted(event.guides)):
        if guide := cycle.chain.guides.get(ref):
            for card in sorted(guide.record.cards.keys() - outcomes.keys()):
                yield f"{card}: no row covers it; add one, `not checked` abstains"
            break
    answered = {cycle.finding(ref) for ref in (*record.carried, *record.resolved)}
    for ref in sorted(state.target_ivs - answered):
        yield (
            f"{ref}: an open IV of this chain; carry it, list it as resolved, or "
            "commit an operator decision first"
        )
    # An inline repair is read again on the same report: its card, the cards beside it
    # and the question what it lost. The other attempted cards keep their verdicts.
    needed: Set[str] | None = attempted
    asking = [item for item in state.inline_repairs if "answer" in item]
    if asking:
        near = {card for item in asking for card in item["also_check"]}
        near |= {item["card"] for item in asking if "card" in item}
        near |= {card for item in asking for card in item.get("unfinished", ())}
        needed = near if attempted is None or not state.running else attempted | near
        clean = state.cards.verified - state.cards.failing
        for item in asking:
            subject = item.get("card") or item["finding"]
            for asked, evidence in zip(item["answer"], ("", "`"), strict=True):
                label, _, template = asked.removeprefix("- **").partition(":** ")
                said = _whole_answer(event.text, label)
                blank = {*EMPTY_EVIDENCE, "", "none", template.lower()}
                if said.strip("` .").lower() in blank:
                    yield f"{subject}: the report lacks its answer: {asked}"
                elif evidence not in said:
                    yield f"{subject}: name in backticks what changed: {asked}"
                elif (
                    evidence
                ):  # no list of files shows a card that only uses the change
                    numbers = {
                        int(number)
                        for number in re.findall(r"IMPL-(\d+)", said.upper())
                    }
                    needed |= {
                        card
                        for card in clean & state.guide.record.cards.keys()
                        if int(card.rpartition("-")[2]) in numbers
                    }
    was = state.cards.verified - state.cards.failing
    was_here = was & state.guide.record.cards.keys()
    for card, word in outcomes.items():
        if needed is not None and card in needed and word == "not checked":
            yield f"{card}: attempted by this report; give it a verdict"
        if word != "not checked" and (
            reason := _unbacked_verdict(card, attempted, was_here)
        ):
            yield reason
        if (
            card in was
            and word not in {"verified", "not checked"}
            and not naming_ivs(cycle, event, card)
        ):
            yield f"{card}: verified before and {word} now; emit an IV that names it"


def _restatement(facts: Facts, event: Document) -> bool:
    """A proven `Source reports` correction restates its report: no new chain link."""
    old = facts.documents.get(event.record.supersedes or "")
    return old is not None and event.ref in round_close._source_corrections(
        {old.path: old.text, event.path: event.text}
    )


def refusals(state: State, event: Document) -> list[str]:
    """Why ``event`` may not follow ``state``, the state before it; empty when it may."""
    if _restatement(state.cycle.facts, event):
        return []
    rules = {OUTCOME: _outcome_refusals, VERIFICATION: _verification_refusals}
    # A draft that lost its Mode line has no role; its Source report gives it one.
    role = event.record.role or (OUTCOME if event.record.source_report else "")
    rule = rules.get(role)
    return list(rule(state, event)) if rule else []


def draft_refusals(root: Path, path: str, text: str) -> list[str]:
    """`refusals` for one document not committed yet, against the cycle it names."""
    facts = read(root, draft={path: text})
    event = facts.drafts[canonical_ref(path)]
    closing = facts.documents.get(event.record.closing_report or "")
    source, citing = event.record.source_report, []
    if source and event.record.mode == "closing":
        goals = {
            goal
            for guide in facts.documents.values()
            if guide.record.role == GUIDE
            and (goal := guide.record.package.get("Goal doc"))
            and source in goal_roots(facts, goal, [])
        }
        source_report = facts.documents.get(source)
        source_head = (
            facts.documents.get(source_report.record.closing_report or "")
            if source_report
            else None
        )
        for ref in dict.fromkeys(
            ref
            for check in (closing, source_head)
            if check
            for ref in sorted(check.guides)
        ):
            guide = facts.documents.get(ref)
            if guide and (goal := guide.record.package.get("Goal doc")):
                state = fold(facts, goal)
                if source in state.cycle.roots or any(
                    source == outcome.ref for outcome in state.cycle.outcomes
                ):
                    return refusals(state, event)
        if goals:
            return list(
                dict.fromkeys(
                    error
                    for goal in sorted(goals)
                    for error in refusals(fold(facts, goal), event)
                )
            )
    if source and event.record.mode != "closing":
        # Such a draft may name no verification: a guide citing its source will do.
        citing = [
            ref
            for ref, document in facts.documents.items()
            for card in document.artifact.cards
            if any(
                canonical_ref(cited).startswith(f"{source}#") for cited in card.sources
            )
        ]
    errors: list[str] = []
    for ref in (
        *event.record.links,
        *sorted(event.guides),
        *sorted(closing.guides if closing else ()),
        *sorted(citing, key=facts.order, reverse=True),
    ):
        guide = facts.documents.get(ref)
        if guide is None or not guide.artifact.cards:
            continue
        if (goal := guide.record.package.get("Goal doc")) and not _restatement(
            facts, event
        ):
            return refusals(fold(facts, goal), event)
        if event.record.role == VERIFICATION and not _restatement(facts, event):
            errors.extend(_head_refusals(guide_chain(facts, ref), event))
        break
    if event.record.role == VERIFICATION:
        errors.extend(
            report_preflight.remeasurement_declaration_errors(
                report_preflight._visible(text), event.artifact
            )
        )
    return errors
