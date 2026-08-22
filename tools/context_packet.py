#!/usr/bin/env python3
"""Build and revalidate stateless packets from exact committed Markdown blobs.

The packet is stdout data, never lifecycle state.  Callers must select complete
original reads whenever this module refuses or revalidation differs.
"""

from __future__ import annotations

import argparse
import base64
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from typing import Any, NoReturn

from markdown_it import MarkdownIt
from markdown_it.common.utils import normalizeReference


SCHEMA_VERSION = 1
TRANSPORT_SCHEMA_VERSION = 1
PROTOCOL_PATH = "references/worker-execution-protocol.md"
FULL_PREFIX_ROUTE = "full-prefix"
COMPACT_TRANSPORT_ROUTE = "candidate-compact-transport-v3"
TARGET_MARKDOWN_TRANSPORT_KIND = "target-markdown"
RECOVERY_CONTRACT = (
    "a CLEAN tree whose HEAD is an ANCESTOR of the expected base runs git merge "
    "--ff-only <base> and PROCEEDS; only a divergent or dirty tree stops."
)
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
IDENTITY = re.compile(r"^(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d{1,3}$")
FINDING_ID = re.compile(r"^(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d{1,3}$")
EVIDENCE_ID = re.compile(r"\bE-\d{1,3}\b")
EVIDENCE_RANGE = re.compile(r"\bE-(\d{1,3})[ \t]*[–—-][ \t]*(?:E-)?(\d{1,3})\b")
IDENTITY_IN_TEXT = re.compile(
    r"\b(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF|IMPL)-\d{1,3}\b"
)
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)(?:[ \t]+#+[ \t]*)?(?:\r\n|\r|\n)?$")
FIELD = re.compile(r"^(?:- )?\*\*([^*]+):\*\*[ \t]*(.*?)(?:\r?\n)?$")
BACKTICK = re.compile(r"`([^`]+)`")
INLINE_REF_CANDIDATE = re.compile(
    r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]+\.md#[A-Za-z0-9_-]+)"
)
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:[ \t]+[^)]*)?\)")
REFERENCE_STYLE_LINK = re.compile(r"!?\[([^\]\r\n]+)\]\[([^\]\r\n]*)\]")
SHORTCUT_REFERENCE = re.compile(r"\[([^\]\r\n]+)\](?![\[(])")
PACKAGE_FIELDS = ("Goal doc", "First guide", "Parent cycle", "Start profile")
QUOTED_BLOCKS = frozenset({"fence", "code_block", "html_block"})
COMMONMARK = MarkdownIt("commonmark")


class PacketRefused(RuntimeError):
    """The requested extraction is unsafe; the caller must use full reads."""

    def __init__(
        self, message: str, paths: Sequence[str] = (), *, blocking: bool = False
    ) -> None:
        super().__init__(message)
        self.paths = tuple(paths)
        self.blocking = blocking


@dataclass(frozen=True)
class Line:
    start: int
    end: int
    raw: bytes
    text: str


@dataclass(frozen=True)
class Document:
    path: str
    blob: bytes
    lines: tuple[Line, ...]
    inert: frozenset[int]
    headings: tuple[tuple[int, int, str], ...]
    references: tuple[tuple[str, str], ...]


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _refuse(
    message: str, paths: Sequence[str] = (), *, blocking: bool = False
) -> NoReturn:
    raise PacketRefused(message, paths, blocking=blocking)


def _safe_path(raw: str) -> str:
    if (
        not raw
        or "\\" in raw
        or ":" in raw
        or any(ord(character) < 32 or ord(character) == 127 for character in raw)
    ):
        _refuse(f"unsupported repository path {raw!r}")
    candidate = PurePosixPath(raw)
    if candidate.is_absolute() or any(
        part in {"", ".", ".."} for part in candidate.parts
    ):
        _refuse(f"path is not a contained repository-relative path: {raw!r}")
    if candidate.parts[0] == ".git" or candidate.suffix.lower() != ".md":
        _refuse(f"unsupported artifact path {raw!r}")
    canonical = candidate.as_posix()
    if canonical != raw:
        _refuse(f"repository path is not canonical: {raw!r}")
    return canonical


def parse_ref(raw: str) -> tuple[str, str]:
    if raw.count("#") != 1:
        _refuse(f"request must be one exact path#ID ref: {raw!r}")
    path, identity = raw.split("#", 1)
    path = _safe_path(path)
    if not IDENTITY.fullmatch(identity):
        _refuse(f"unsupported identity {identity!r}", (path,))
    return path, identity


def _recover_safe_path(raw: str) -> str | None:
    candidate = raw.strip("<>").split("#", 1)[0]
    try:
        return _safe_path(candidate)
    except PacketRefused:
        return None


def _git(root: Path, *argv: str) -> bytes:
    environment = os.environ.copy()
    for name in (
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_COMMON_DIR",
        "GIT_DIR",
        "GIT_INDEX_FILE",
        "GIT_NAMESPACE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_WORK_TREE",
    ):
        environment.pop(name, None)
    environment.update(
        {
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0",
        }
    )
    try:
        result = subprocess.run(
            ("git", *argv),
            cwd=root,
            check=False,
            capture_output=True,
            timeout=60,
            env=environment,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        _refuse(f"git {' '.join(argv)} unavailable: {error}", blocking=True)
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        _refuse(
            f"git {' '.join(argv)} failed: {detail or result.returncode}",
            blocking=True,
        )
    return result.stdout


def _validate_repository_and_commit(root: Path, commit: str) -> Path:
    root = root.resolve()
    if not FULL_SHA.fullmatch(commit):
        _refuse("commit must be an exact lowercase 40-character SHA", blocking=True)
    top = Path(_git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    if top != root:
        _refuse(f"root must be the repository top level: {top}", blocking=True)
    _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
    resolved = _git(root, "rev-parse", f"{commit}^{{commit}}").decode().strip()
    if resolved != commit:
        _refuse(f"commit did not resolve byte-exactly: {commit}", blocking=True)
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if head != commit:
        _refuse(
            f"consumer checkout HEAD {head} is not the expected base {commit}",
            blocking=True,
        )
    return root


def _blob_at(root: Path, commit: str, path: str) -> bytes:
    object_name = f"{commit}:{path}"
    try:
        kind = _git(root, "cat-file", "-t", object_name).decode().strip()
    except PacketRefused as error:
        _refuse(
            f"committed artifact is unavailable: {path}: {error}",
            (path,),
            blocking=True,
        )
    if kind != "blob":
        _refuse(f"artifact is not a committed blob: {path}", (path,), blocking=True)
    try:
        return _git(root, "cat-file", "-p", object_name)
    except PacketRefused as error:
        _refuse(
            f"committed artifact could not be read: {path}: {error}",
            (path,),
            blocking=True,
        )


def _document(path: str, blob: bytes) -> Document:
    try:
        text = blob.decode("utf-8", errors="strict")
    except UnicodeDecodeError as error:
        _refuse(f"artifact is not UTF-8 Markdown: {path}: {error}")
    if "<!--" in text or "-->" in text:
        _refuse(f"HTML comments are unsupported packet structure: {path}")

    raw_lines: list[bytes] = []
    start = 0
    while start < len(blob):
        cursor = start
        while cursor < len(blob) and blob[cursor] not in {10, 13}:
            cursor += 1
        if cursor == len(blob):
            raw_lines.append(blob[start:cursor])
            break
        end = cursor + 1
        if blob[cursor] == 13 and end < len(blob) and blob[end] == 10:
            end += 1
        raw_lines.append(blob[start:end])
        start = end
    lines: list[Line] = []
    offset = 0
    for raw_line in raw_lines:
        decoded = raw_line.decode("utf-8", errors="strict")
        lines.append(Line(offset, offset + len(raw_line), raw_line, decoded))
        offset += len(raw_line)
    if offset != len(blob) or "\x00" in text:
        _refuse(f"unsupported byte structure in {path}")

    inert: set[int] = set()
    environment: dict[str, Any] = {}
    tokens = COMMONMARK.parse(text, environment)
    for token in tokens:
        if token.type not in QUOTED_BLOCKS or token.map is None:
            continue
        block_start, block_end = token.map
        inert.update(range(block_start, min(block_end, len(lines))))

    headings: list[tuple[int, int, str]] = []
    for index, line in enumerate(lines):
        if index in inert:
            continue
        match = HEADING.match(line.text)
        if match:
            headings.append((index, len(match.group(1)), match.group(2).strip()))
    references = tuple(
        (label, value["href"])
        for label, value in environment.get("references", {}).items()
    )
    return Document(
        path,
        blob,
        tuple(lines),
        frozenset(inert),
        tuple(headings),
        references,
    )


def _section(document: Document, title: str, depth: int) -> tuple[int, int]:
    matches = [item for item in document.headings if item[1:] == (depth, title)]
    if len(matches) != 1:
        _refuse(
            f"expected one supported {'#' * depth} {title} section in {document.path}; "
            f"found {len(matches)}"
        )
    start_index = matches[0][0]
    end_index = len(document.lines)
    for index, candidate_depth, _ in document.headings:
        if index > start_index and candidate_depth <= depth:
            end_index = index
            break
    start = document.lines[start_index].start
    end = (
        document.lines[end_index].start
        if end_index < len(document.lines)
        else len(document.blob)
    )
    return start, end


def _has_section(document: Document, title: str, depth: int) -> bool:
    return any(item[1:] == (depth, title) for item in document.headings)


def _finding_heading(document: Document) -> str:
    candidates = [
        title
        for _, depth, title in document.headings
        if depth == 2 and re.fullmatch(r"Findings(?: \(.*\))?", title)
    ]
    if len(candidates) != 1:
        _refuse(
            f"expected one supported Findings section in {document.path}; found {len(candidates)}"
        )
    return candidates[0]


def _table_cells(line: Line) -> tuple[str, ...] | None:
    stripped = line.text.rstrip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        return None
    return tuple(cell.strip() for cell in stripped[1:-1].split("|"))


def _unique_table_row(
    document: Document, heading: str, first_cell: str, *, exact_ref: bool = False
) -> Line:
    rows: list[Line] = []
    start, end = _section(document, heading, 2)
    for index, line in enumerate(document.lines):
        if index in document.inert or line.start < start or line.end > end:
            continue
        cells = _table_cells(line)
        accepted_first_cells = (
            {first_cell, f"`{first_cell}`"} if exact_ref else {first_cell}
        )
        if cells and cells[0] in accepted_first_cells:
            rows.append(line)
    if len(rows) != 1:
        _refuse(
            f"expected {first_cell!r} exactly once in {document.path} ## {heading}; "
            f"found {len(rows)}"
        )
    return rows[0]


def _handoff(document: Document) -> tuple[int, int, dict[str, str]]:
    start, end = _section(document, "Handoff", 2)
    fields: dict[str, str] = {}
    for index, line in enumerate(document.lines):
        if (
            index in document.inert
            or line.start < start
            or line.end > end
            or line.text.startswith("## ")
        ):
            continue
        match = re.match(
            r"^- (Source|Scope|State|Evidence|Next):[ \t]*(.*?)(?:\r?\n)?$", line.text
        )
        if not match:
            continue
        name, value = match.groups()
        if name in fields or not value.strip():
            _refuse(f"ambiguous or empty Handoff {name} in {document.path}")
        fields[name] = value.strip()
    required = {"Source", "Scope", "State", "Evidence", "Next"}
    if set(fields) != required:
        _refuse(f"legacy or incomplete Handoff in {document.path}")
    return start, end, fields


def _package_tuple(
    document: Document,
) -> tuple[dict[str, str], tuple[Line, ...]] | None:
    top_level = [item for item in document.headings if item[1] == 1]
    if len(top_level) != 1:
        return None
    heading_index = top_level[0][0]
    region_end = next(
        (index for index, _, _ in document.headings if index > heading_index),
        len(document.lines),
    )
    found: dict[str, list[tuple[str, Line]]] = {}
    accepted = set(PACKAGE_FIELDS) | {"Severity filter", "Severity floor"}
    for index, line in enumerate(document.lines):
        if index in document.inert or not heading_index < index < region_end:
            continue
        match = FIELD.match(line.text)
        if match and match.group(1) in accepted:
            found.setdefault(match.group(1), []).append((match.group(2).strip(), line))
    if not any(field in found for field in ("Goal doc", "First guide", "Parent cycle")):
        return None
    severity = [
        field for field in ("Severity filter", "Severity floor") if field in found
    ]
    required = list(PACKAGE_FIELDS)
    if len(severity) != 1:
        _refuse(f"package tuple needs exactly one severity field in {document.path}")
    required.append(severity[0])
    values: dict[str, str] = {}
    lines: list[Line] = []
    for field in required:
        entries = found.get(field, [])
        if len(entries) != 1 or not entries[0][0]:
            _refuse(
                f"package tuple field {field!r} is missing or ambiguous in {document.path}"
            )
        values[field] = entries[0][0]
        lines.append(entries[0][1])
    return values, tuple(lines)


def _card_section(document: Document, identity: str) -> tuple[int, int, bytes]:
    matches = [
        item
        for item in document.headings
        if item[1] == 3 and re.match(rf"^{re.escape(identity)}:", item[2])
    ]
    if len(matches) != 1:
        _refuse(
            f"expected card {identity} exactly once in {document.path}; found {len(matches)}"
        )
    start_index = matches[0][0]
    end_index = len(document.lines)
    for index, depth, _ in document.headings:
        if index > start_index and depth <= 3:
            end_index = index
            break
    start = document.lines[start_index].start
    end = (
        document.lines[end_index].start
        if end_index < len(document.lines)
        else len(document.blob)
    )
    return start, end, document.blob[start:end]


def _source_refs(
    document: Document, start: int, end: int, artifact_path: str
) -> tuple[str, ...]:
    lines = [
        line.text.rstrip("\r\n")
        for index, line in enumerate(document.lines)
        if index not in document.inert and line.start >= start and line.end <= end
    ]
    starts = [
        index for index, line in enumerate(lines) if line.startswith("**Source:**")
    ]
    if len(starts) != 1:
        _refuse(f"card in {artifact_path} has missing or ambiguous Source field")
    block = [lines[starts[0]]]
    for line in lines[starts[0] + 1 :]:
        if not line.strip() or line.startswith(("**", "#")):
            break
        block.append(line)
    tokens = BACKTICK.findall("\n".join(block))
    refs: list[str] = []
    known_paths: list[str] = []
    inventory_previous: str | None = None
    for token in tokens:
        candidate = (
            inventory_previous + token
            if token.startswith("#") and inventory_previous is not None
            else token
        )
        recovered = _recover_safe_path(candidate)
        if recovered is None:
            continue
        inventory_previous = recovered
        if recovered not in known_paths:
            known_paths.append(recovered)
    previous_path: str | None = None
    for token in tokens:
        if token.startswith("#"):
            if previous_path is None:
                _refuse(f"abbreviated Source ref has no path in {artifact_path}")
            candidate = previous_path + token
        else:
            candidate = token
        try:
            path, identity = parse_ref(candidate)
        except PacketRefused as error:
            _refuse(
                f"unsupported Source ref {candidate!r} in {artifact_path}: {error}",
                (*known_paths, *error.paths),
                blocking=error.blocking,
            )
        if not FINDING_ID.fullmatch(identity):
            _refuse(
                f"card Source is not a finding ref: {candidate}",
                (*known_paths, path),
            )
        previous_path = path
        if path not in known_paths:
            known_paths.append(path)
        refs.append(f"{path}#{identity}")
    if not refs:
        _refuse(f"card in {artifact_path} has no supported exact Source refs")
    if len(refs) != len(set(refs)):
        _refuse(f"card in {artifact_path} duplicates a Source identity")
    return tuple(refs)


def _reader_visible_slice(document: Document, start: int, end: int) -> bytes:
    return b"".join(
        line.raw
        for index, line in enumerate(document.lines)
        if index not in document.inert and line.start >= start and line.end <= end
    )


def _evidence_refs(text: str) -> tuple[str, ...]:
    refs = set(EVIDENCE_ID.findall(text))
    for match in EVIDENCE_RANGE.finditer(text):
        start_text, end_text = match.groups()
        start = int(start_text)
        end = int(end_text)
        if start > end or end - start > 100:
            _refuse(f"unsupported evidence range {match.group(0)!r}")
        width = max(len(start_text), len(end_text))
        refs.update(f"E-{value:0{width}d}" for value in range(start, end + 1))
    return tuple(sorted(refs))


def _linked_refs(data: bytes, document: Document) -> tuple[str, ...]:
    text = data.decode("utf-8", errors="strict")
    current_path = document.path
    refs: set[str] = set()
    known_paths: list[str] = []

    inline_candidates = INLINE_REF_CANDIDATE.findall(text)
    backtick_candidates: list[tuple[str | None, str]] = []
    for line in text.splitlines():
        previous_path: str | None = None
        for token in BACKTICK.findall(line):
            if ".md#" in token:
                recovered = _recover_safe_path(token)
                if recovered is not None:
                    previous_path = recovered
                backtick_candidates.append((token, token))
            elif token.startswith("#") and IDENTITY.fullmatch(token[1:]):
                candidate = previous_path + token if previous_path is not None else None
                backtick_candidates.append((candidate, token))
    markdown_targets = [target.strip("<>") for target in MARKDOWN_LINK.findall(text)]
    definitions = dict(document.references)
    reference_targets: list[str] = []
    reference_matches = list(REFERENCE_STYLE_LINK.finditer(text))
    for match in reference_matches:
        target = definitions.get(normalizeReference(match.group(2) or match.group(1)))
        if target is not None:
            reference_targets.append(target)
    shortcut_matches = list(SHORTCUT_REFERENCE.finditer(text))
    for match in shortcut_matches:
        target = definitions.get(normalizeReference(match.group(1)))
        if target is not None:
            reference_targets.append(target)
    for candidate in (
        *inline_candidates,
        *(candidate for candidate, _ in backtick_candidates if candidate is not None),
        *markdown_targets,
        *reference_targets,
    ):
        recovered = _recover_safe_path(candidate)
        if recovered is not None and recovered not in known_paths:
            known_paths.append(recovered)

    def remember(candidate: str) -> None:
        try:
            path, identity = parse_ref(candidate)
        except PacketRefused as error:
            _refuse(
                f"unsupported exact reference {candidate!r} in {current_path}: {error}",
                (*known_paths, *error.paths),
                blocking=error.blocking,
            )
        if path not in known_paths:
            known_paths.append(path)
        refs.add(f"{path}#{identity}")

    def refuse_link(message: str, paths: Sequence[str] = ()) -> NoReturn:
        _refuse(message, (*known_paths, *paths))

    def paths_for_target(target: str) -> tuple[str, ...]:
        target = target.strip("<>")
        try:
            if "#" in target:
                path, _ = parse_ref(target)
                return (path,)
            if target.endswith(".md"):
                return (_safe_path(target),)
        except PacketRefused as error:
            return error.paths
        return ()

    for candidate in inline_candidates:
        remember(candidate)
    for candidate, token in backtick_candidates:
        if candidate is None:
            refuse_link(
                f"unsupported abbreviated cross-reference {token!r} in {current_path}"
            )
        remember(candidate)
    for match in reference_matches:
        label = match.group(2) or match.group(1)
        target = definitions.get(normalizeReference(label))
        refuse_link(
            f"unsupported reference-style Markdown link in {current_path}",
            paths_for_target(target) if target is not None else (),
        )
    for match in shortcut_matches:
        target = definitions.get(normalizeReference(match.group(1)))
        if target is not None:
            refuse_link(
                f"unsupported shortcut-reference Markdown link in {current_path}",
                paths_for_target(target),
            )
    for raw_target in markdown_targets:
        target = raw_target
        if target.startswith("#") and IDENTITY.fullmatch(target[1:]):
            remember(f"{current_path}{target}")
            continue
        if "#" in target:
            remember(target)
            continue
        linked_paths: tuple[str, ...] = ()
        if target.endswith(".md"):
            try:
                linked_paths = (_safe_path(target),)
            except PacketRefused:
                linked_paths = ()
        refuse_link(
            f"unresolved or unsupported Markdown link {target!r} in {current_path}",
            linked_paths,
        )
    return tuple(sorted(refs))


class PacketBuilder:
    def __init__(self, root: Path, commit: str) -> None:
        self.root = _validate_repository_and_commit(root, commit)
        self.commit = commit
        self.documents: dict[str, Document] = {}
        self.attempted_paths: list[str] = []
        self.anchors: dict[str, dict[str, Any]] = {}
        self.selections: dict[str, dict[str, Any]] = {}
        self.handoffs: dict[str, dict[str, str]] = {}
        self.packages: dict[str, dict[str, str]] = {}

    def document(self, path: str) -> Document:
        if path not in self.attempted_paths:
            self.attempted_paths.append(path)
        if path not in self.documents:
            self.documents[path] = _document(
                path, _blob_at(self.root, self.commit, path)
            )
        return self.documents[path]

    def anchor(
        self,
        key: str,
        kind: str,
        document: Document,
        start: int,
        end: int,
        heading: str,
    ) -> str:
        if start < 0 or end <= start or end > len(document.blob):
            _refuse(f"invalid extracted range for {key}")
        data = document.blob[start:end]
        value = {
            "key": key,
            "kind": kind,
            "artifact_path": document.path,
            "heading": heading,
            "start_byte": start,
            "end_byte": end,
            "sha256": _sha256(data),
            "bytes_b64": base64.b64encode(data).decode("ascii"),
        }
        previous = self.anchors.get(key)
        if previous is not None and previous != value:
            _refuse(f"ambiguous anchor {key}")
        self.anchors[key] = value
        return key

    def common(self, document: Document) -> None:
        if document.path in self.handoffs:
            return
        start, end, fields = _handoff(document)
        self.anchor(
            f"handoff:{document.path}", "handoff", document, start, end, "## Handoff"
        )
        self.handoffs[document.path] = fields
        package = _package_tuple(document)
        if package is None:
            return
        values, lines = package
        for line in lines:
            field_match = FIELD.match(line.text)
            assert field_match is not None
            field = field_match.group(1)
            self.anchor(
                f"package:{document.path}:{field}",
                "package-field",
                document,
                line.start,
                line.end,
                "metadata",
            )
        self.packages[document.path] = values

    def add(self, ref: str, requested: bool) -> None:
        path, identity = parse_ref(ref)
        canonical = f"{path}#{identity}"
        if canonical in self.selections:
            if requested:
                self.selections[canonical]["requested"] = True
            return
        document = self.document(path)
        self.common(document)
        if identity.startswith("IMPL-"):
            if path not in self.packages:
                _refuse(f"implementation guide package tuple is missing in {path}")
            start, end, _ = _card_section(document, identity)
            primary = self.anchor(
                f"primary:{canonical}",
                "card-section",
                document,
                start,
                end,
                f"### {identity}:",
            )
            sources = _source_refs(document, start, end, path)
            selection = {
                "ref": canonical,
                "kind": "card",
                "requested": requested,
                "primary_anchor": primary,
                "effect_anchor": None,
                "evidence_anchors": [],
                "support_anchors": [],
                "source_refs": list(sources),
                "linked_refs": [],
            }
            self.selections[canonical] = selection
            linked = _linked_refs(_reader_visible_slice(document, start, end), document)
            selection["linked_refs"] = list(linked)
            dependencies = tuple(dict.fromkeys((*sources, *linked)))
            for source in dependencies:
                source_path, _ = parse_ref(source)
                self.document(source_path)
            for source in dependencies:
                if source == canonical:
                    continue
                self.add(source, requested=False)
            return

        if not FINDING_ID.fullmatch(identity):
            _refuse(f"unsupported finding identity {identity}")
        finding_heading = _finding_heading(document)
        finding = _unique_table_row(document, finding_heading, identity)
        primary = self.anchor(
            f"primary:{canonical}",
            "finding-row",
            document,
            finding.start,
            finding.end,
            f"## {finding_heading}",
        )
        effect_ref = canonical
        effect = _unique_table_row(
            document, "Expected effects", effect_ref, exact_ref=True
        )
        effect_anchor = self.anchor(
            f"effect:{canonical}",
            "expected-effect-row",
            document,
            effect.start,
            effect.end,
            "## Expected effects",
        )
        support_anchors: list[str] = []
        support_rows = b""
        if _has_section(document, "Execution preview", 2):
            preview = _unique_table_row(
                document, "Execution preview", identity, exact_ref=True
            )
            support_rows += preview.raw
            support_anchors.append(
                self.anchor(
                    f"preview:{canonical}",
                    "execution-preview-row",
                    document,
                    preview.start,
                    preview.end,
                    "## Execution preview",
                )
            )
        evidence_ids = _evidence_refs(
            (finding.raw + effect.raw + support_rows).decode()
        )
        evidence_anchors: list[str] = []
        evidence_rows = b""
        if evidence_ids:
            _section(document, "Research evidence", 2)
        for evidence_id in evidence_ids:
            row = _unique_table_row(document, "Research evidence", evidence_id)
            evidence_rows += row.raw
            evidence_anchors.append(
                self.anchor(
                    f"evidence:{path}#{evidence_id}",
                    "evidence-row",
                    document,
                    row.start,
                    row.end,
                    "## Research evidence",
                )
            )
        scope = self.handoffs[path]["Scope"]
        if identity not in set(IDENTITY_IN_TEXT.findall(scope)):
            _refuse(f"Handoff Scope omits selected identity {canonical}")
        selected = finding.raw + effect.raw + support_rows + evidence_rows
        selection = {
            "ref": canonical,
            "kind": "finding",
            "requested": requested,
            "primary_anchor": primary,
            "effect_anchor": effect_anchor,
            "evidence_anchors": evidence_anchors,
            "support_anchors": support_anchors,
            "source_refs": [],
            "linked_refs": [],
        }
        self.selections[canonical] = selection
        linked = _linked_refs(selected, document)
        selection["linked_refs"] = list(linked)
        for linked_ref in linked:
            if linked_ref == canonical:
                continue
            linked_path, _ = parse_ref(linked_ref)
            self.document(linked_path)
        for linked_ref in linked:
            if linked_ref != canonical:
                self.add(linked_ref, requested=False)

    def finish(self, requests: Sequence[str]) -> dict[str, Any]:
        artifact_order = {path: index for index, path in enumerate(self.documents)}
        anchors = sorted(
            self.anchors.values(),
            key=lambda item: (
                artifact_order[item["artifact_path"]],
                item["start_byte"],
                item["end_byte"],
                item["key"],
            ),
        )
        extracted = b"".join(base64.b64decode(item["bytes_b64"]) for item in anchors)
        selections = list(self.selections.values())
        requested_coverage = [
            {
                "ref": ref,
                "occurrences": sum(
                    1
                    for selection in selections
                    if selection["ref"] == ref and selection["requested"]
                ),
                "primary_anchor": f"primary:{ref}",
            }
            for ref in requests
        ]
        if any(item["occurrences"] != 1 for item in requested_coverage):
            _refuse("requested identity coverage is not exact-once")
        return {
            "schema_version": SCHEMA_VERSION,
            "decision": "packet",
            "commit": self.commit,
            "requests": list(requests),
            "full_read_paths": list(self.documents),
            "artifacts": [
                {
                    "path": path,
                    "whole_sha256": _sha256(document.blob),
                    "byte_count": len(document.blob),
                    "handoff": self.handoffs[path],
                    "package_tuple": self.packages.get(path),
                }
                for path, document in self.documents.items()
            ],
            "anchors": anchors,
            "coverage": {
                "requested": requested_coverage,
                "included": selections,
                "exact_once": True,
            },
            "extracted_sha256": _sha256(extracted),
        }


def build_packet(root: Path, commit: str, requests: Sequence[str]) -> dict[str, Any]:
    if not requests:
        _refuse("at least one exact request is required")
    canonical = ["#".join(parse_ref(item)) for item in requests]
    if len(canonical) != len(set(canonical)):
        _refuse("duplicate requested identity")
    builder = PacketBuilder(root, commit)
    for request in canonical:
        builder.add(request, requested=True)
    return builder.finish(canonical)


def _fallback_paths(requests: Sequence[Any]) -> list[str]:
    paths: list[str] = []
    for request in requests:
        if not isinstance(request, str):
            continue
        try:
            raw_path = request.split("#", 1)[0]
            path = _safe_path(raw_path)
        except PacketRefused:
            continue
        if path not in paths:
            paths.append(path)
    return paths


def refusal(
    commit: str,
    requests: Sequence[Any],
    reason: str,
    extra_paths: Sequence[str] = (),
    *,
    blocking: bool = False,
) -> dict[str, Any]:
    paths = _fallback_paths(requests)
    for raw_path in extra_paths:
        try:
            path = _safe_path(raw_path)
        except PacketRefused:
            continue
        if path not in paths:
            paths.append(path)
    return {
        "schema_version": SCHEMA_VERSION,
        "decision": "blocked" if blocking or not paths else "full-read",
        "commit": commit,
        "requests": list(requests),
        "full_read_paths": paths,
        "reasons": [reason],
    }


def build_or_refuse(root: Path, commit: str, requests: Sequence[str]) -> dict[str, Any]:
    builder: PacketBuilder | None = None
    try:
        builder = PacketBuilder(root, commit)
        if not requests:
            _refuse("at least one exact request is required")
        canonical = ["#".join(parse_ref(item)) for item in requests]
        if len(canonical) != len(set(canonical)):
            _refuse("duplicate requested identity")
        for request in canonical:
            builder.add(request, requested=True)
        return builder.finish(canonical)
    except PacketRefused as error:
        discovered = tuple(builder.attempted_paths) if builder is not None else ()
        discovered += error.paths
        blocking = error.blocking
        if builder is not None:
            for path in (*_fallback_paths(requests), *error.paths):
                if path in builder.documents:
                    continue
                try:
                    builder.document(path)
                except PacketRefused as read_error:
                    blocking = blocking or read_error.blocking
                    discovered += read_error.paths
            discovered = (*builder.attempted_paths, *discovered)
        return refusal(commit, requests, str(error), discovered, blocking=blocking)


def _validate_cross_file_anchors(packet: dict[str, Any]) -> None:
    artifacts = packet.get("artifacts")
    anchors = packet.get("anchors")
    if not isinstance(artifacts, list) or not isinstance(anchors, list):
        _refuse("packet artifacts/anchors are missing")
    artifact_paths: set[str] = set()
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            _refuse("packet artifact is not an object")
        path = artifact.get("path")
        if not isinstance(path, str):
            _refuse("packet artifact path is not a string")
        try:
            canonical_path = _safe_path(path)
        except PacketRefused as error:
            _refuse(f"packet artifact path is unsafe: {error}")
        if canonical_path in artifact_paths:
            _refuse("artifact paths are missing or duplicated")
        artifact_paths.add(canonical_path)
    for anchor in anchors:
        if not isinstance(anchor, dict):
            _refuse("packet anchor is not an object")
        anchor_path = anchor.get("artifact_path")
        if not isinstance(anchor_path, str) or anchor_path not in artifact_paths:
            _refuse("cross-file or unresolved packet anchor")
        key = anchor.get("key")
        if not isinstance(key, str):
            _refuse("anchor key is missing")
        if key.startswith(("primary:", "effect:")):
            ref = key.split(":", 1)[1]
            path, _ = parse_ref(ref)
            if path != anchor["artifact_path"]:
                _refuse("cross-file packet anchor")
        if key.startswith("evidence:"):
            evidence = key.split(":", 1)[1]
            path, _, identity = evidence.partition("#")
            if _safe_path(path) != anchor["artifact_path"] or not EVIDENCE_ID.fullmatch(
                identity
            ):
                _refuse("cross-file evidence anchor")


def verify_packet(
    root: Path, commit: str, expected_requests: Sequence[str], packet: Any
) -> dict[str, Any]:
    recomputed = build_or_refuse(root, commit, expected_requests)
    if recomputed.get("decision") != "packet":
        return recomputed
    trusted_paths = recomputed["full_read_paths"]
    canonical_requests = recomputed["requests"]
    try:
        if not isinstance(packet, dict):
            _refuse("packet root is not an object")
        if (
            packet.get("schema_version") != SCHEMA_VERSION
            or packet.get("decision") != "packet"
        ):
            _refuse("unsupported packet schema or decision")
        if packet.get("commit") != commit:
            _refuse("packet commit differs from the expected base")
        if packet.get("requests") != canonical_requests:
            _refuse("packet requests differ from caller-supplied expected refs")
        _validate_cross_file_anchors(packet)
        if packet != recomputed:
            _refuse("packet differs from recomputed committed bytes or coverage")
        return packet
    except PacketRefused as error:
        return refusal(
            commit,
            canonical_requests,
            str(error),
            trusted_paths,
            blocking=error.blocking,
        )


def protocol_bytes(toolkit_root: Path | None = None) -> bytes:
    root = (toolkit_root or Path(__file__).resolve().parents[1]).resolve()
    protocol = root / PROTOCOL_PATH
    try:
        return protocol.read_bytes()
    except OSError as error:
        _refuse(f"canonical worker protocol unavailable: {error}")


def _stable_worker_prefix(root: Path, data: bytes) -> str:
    return (
        f"Worker protocol: {PROTOCOL_PATH}\n"
        f"Resolved toolkit: {root}\n"
        f"Worker protocol SHA256: sha256:{_sha256(data)}\n"
        "Worker protocol bootstrap: before work, recompute that digest from the "
        "resolved toolkit, read the canonical protocol in full, and BLOCK on a "
        "missing file or mismatch.\n"
        f"Recovery contract: {RECOVERY_CONTRACT}\n"
    )


def stable_worker_prefix(toolkit_root: Path | None = None) -> str:
    root = (toolkit_root or Path(__file__).resolve().parents[1]).resolve()
    return _stable_worker_prefix(root, protocol_bytes(root))


def full_worker_prefix(toolkit_root: Path | None = None) -> bytes:
    """The pre-D2 launch prefix: identity followed by exact canonical bytes."""

    root = (toolkit_root or Path(__file__).resolve().parents[1]).resolve()
    data = protocol_bytes(root)
    return _stable_worker_prefix(root, data).encode() + b"\n" + data


def _canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _safe_full_read_path(raw: str) -> str:
    """Validate a generic committed original for the retained full route.

    Packet extraction deliberately accepts only Markdown.  The fallback must
    still name a safe original when an explicit candidate request mentions code
    or an external/vault-like input, so this narrower helper validates path
    containment without pretending non-Markdown can be packetized.
    """
    if (
        not raw
        or "\\" in raw
        or ":" in raw
        or any(ord(character) < 32 or ord(character) == 127 for character in raw)
    ):
        _refuse(f"unsupported original-read path {raw!r}")
    candidate = PurePosixPath(raw)
    if candidate.is_absolute() or any(
        part in {"", ".", ".."} for part in candidate.parts
    ):
        _refuse(f"original-read path is not contained: {raw!r}")
    if not candidate.parts or candidate.parts[0] == ".git":
        _refuse(f"unsupported original-read path {raw!r}")
    canonical = candidate.as_posix()
    if canonical != raw:
        _refuse(f"original-read path is not canonical: {raw!r}")
    return canonical


def _full_read_path_from_request(raw: Any) -> str:
    if not isinstance(raw, str):
        _refuse("transport requests must be strings")
    path, _separator, _identity = raw.partition("#")
    return _safe_full_read_path(path)


def _ordered_unique(values: Sequence[str]) -> list[str]:
    ordered: list[str] = []
    for value in values:
        if value not in ordered:
            ordered.append(value)
    return ordered


def _transport_protocol_binding(toolkit_root: Path | None) -> dict[str, Any]:
    root = (toolkit_root or Path(__file__).resolve().parents[1]).resolve()
    data = protocol_bytes(root)
    # Read the canonical protocol once.  A manifest cannot truthfully advertise a
    # digest from one read and prefixes derived from another if the file changes
    # between calls.
    stable = _stable_worker_prefix(root, data).encode("utf-8")
    full = stable + b"\n" + data
    return {
        "path": PROTOCOL_PATH,
        "sha256": _sha256(data),
        "stable_prefix_sha256": _sha256(stable),
        "stable_prefix_bytes": len(stable),
        "full_prefix_sha256": _sha256(full),
        "full_prefix_bytes": len(full),
    }


def _committed_originals(
    root: Path, commit: str, paths: Sequence[str]
) -> tuple[list[str], dict[str, bytes]]:
    canonical = _ordered_unique([_safe_full_read_path(path) for path in paths])
    blobs = {path: _blob_at(root, commit, path) for path in canonical}
    return canonical, blobs


def _transport_envelope(
    *,
    requested_route: Any,
    route: str,
    decision: str,
    source_kind: Any,
    commit: str,
    requests: Sequence[Any],
    protocol: dict[str, Any],
    full_read_paths: Sequence[str],
    original_bytes: Mapping[str, bytes],
    reasons: Sequence[str],
    packet: dict[str, Any] | None = None,
) -> dict[str, Any]:
    full_original_bytes = sum(len(blob) for blob in original_bytes.values())
    result: dict[str, Any] = {
        "schema_version": TRANSPORT_SCHEMA_VERSION,
        "requested_route": requested_route,
        "route": route,
        "decision": decision,
        "source_kind": source_kind,
        "commit": commit,
        "requests": list(requests),
        "protocol": protocol,
        "recovery_contract": RECOVERY_CONTRACT,
        "full_read_paths": list(full_read_paths),
        "protected_reopen_paths": list(full_read_paths),
        "transport_bytes": {
            "full_prefix": protocol["full_prefix_bytes"],
            "complete_originals": full_original_bytes,
            "control_total": protocol["full_prefix_bytes"] + full_original_bytes,
            "stable_prefix": protocol["stable_prefix_bytes"],
            "packet": 0,
            "verification_input": 0,
            "candidate_total": None,
        },
        "reasons": list(reasons),
    }
    if packet is not None:
        packet_bytes = _canonical_json_bytes(packet)
        result["packet"] = packet
        result["packet_sha256"] = _sha256(packet_bytes)
        result["transport_bytes"] = {
            **result["transport_bytes"],
            "packet": len(packet_bytes),
            # The packet is emitted once and consumed once by verification.  This
            # is a byte count, not a token/spend/model-savings assertion.
            "verification_input": len(packet_bytes),
            "candidate_total": (
                protocol["stable_prefix_bytes"] + 2 * len(packet_bytes)
            ),
        }
    return result


def _transport_blocked(
    *,
    requested_route: Any,
    source_kind: Any,
    commit: str,
    requests: Sequence[Any],
    reasons: Sequence[str],
    full_read_paths: Sequence[str] = (),
    toolkit_root: Path | None = None,
) -> dict[str, Any]:
    try:
        protocol = _transport_protocol_binding(toolkit_root)
    except PacketRefused as error:
        protocol = {
            "path": PROTOCOL_PATH,
            "sha256": None,
            "stable_prefix_sha256": None,
            "stable_prefix_bytes": 0,
            "full_prefix_sha256": None,
            "full_prefix_bytes": 0,
        }
        reasons = [*reasons, str(error)]
    return _transport_envelope(
        requested_route=requested_route,
        route=FULL_PREFIX_ROUTE,
        decision="blocked",
        source_kind=source_kind,
        commit=commit,
        requests=requests,
        protocol=protocol,
        full_read_paths=full_read_paths,
        original_bytes={},
        reasons=reasons,
    )


def _candidate_markdown_tuple(requests: Sequence[str]) -> tuple[str, ...]:
    """Accept one exact committed Markdown artifact's ordered request tuple."""
    if not requests:
        _refuse("candidate compact transport requires at least one exact request")
    canonical = tuple("#".join(parse_ref(request)) for request in requests)
    if len(set(canonical)) != len(canonical):
        _refuse("candidate compact transport rejects duplicate requests")
    paths = {parse_ref(request)[0] for request in canonical}
    if len(paths) != 1:
        _refuse(
            "candidate compact transport rejects cross-file request tuples; "
            "use full-prefix with complete originals"
        )
    return canonical


def build_transport_manifest(
    root: Path,
    commit: str,
    requests: Sequence[str],
    *,
    route: str = FULL_PREFIX_ROUTE,
    source_kind: str = TARGET_MARKDOWN_TRANSPORT_KIND,
    original_paths: Sequence[str] = (),
    toolkit_root: Path | None = None,
) -> dict[str, Any]:
    """Select a stateless worker transport route for one pinned launch tuple.

    The unflagged route is always ``full-prefix``.  The compact route is an
    explicit prospective V3 candidate only; this function builds evidence and
    never records admission or changes a launch default.
    """
    requested_route: Any = route
    try:
        target_root = _validate_repository_and_commit(root, commit)
        protocol = _transport_protocol_binding(toolkit_root)
        requested_paths = [
            _full_read_path_from_request(request) for request in requests
        ]
        supplied_paths = [_safe_full_read_path(path) for path in original_paths]
    except PacketRefused as error:
        fallback_paths: list[str] = []
        for request in requests:
            try:
                fallback_paths.append(_full_read_path_from_request(request))
            except PacketRefused:
                continue
        for path in original_paths:
            try:
                fallback_paths.append(_safe_full_read_path(path))
            except PacketRefused:
                continue
        return _transport_blocked(
            requested_route=requested_route,
            source_kind=source_kind,
            commit=commit,
            requests=requests,
            reasons=[str(error)],
            full_read_paths=_ordered_unique(fallback_paths),
            toolkit_root=toolkit_root,
        )

    packet_result = build_or_refuse(target_root, commit, requests)
    packet_paths = packet_result.get("full_read_paths", [])
    if not isinstance(packet_paths, list) or any(
        not isinstance(path, str) for path in packet_paths
    ):
        return _transport_blocked(
            requested_route=requested_route,
            source_kind=source_kind,
            commit=commit,
            requests=requests,
            reasons=["packet fallback paths are malformed"],
            full_read_paths=_ordered_unique([*requested_paths, *supplied_paths]),
            toolkit_root=toolkit_root,
        )
    try:
        full_read_paths, originals = _committed_originals(
            target_root,
            commit,
            [*requested_paths, *supplied_paths, *packet_paths],
        )
    except PacketRefused as error:
        return _transport_blocked(
            requested_route=requested_route,
            source_kind=source_kind,
            commit=commit,
            requests=requests,
            reasons=[str(error), *packet_result.get("reasons", [])],
            full_read_paths=_ordered_unique([*requested_paths, *supplied_paths]),
            toolkit_root=toolkit_root,
        )

    fallback_reasons: list[str] = []
    if route != COMPACT_TRANSPORT_ROUTE:
        fallback_reasons.append("full-prefix remains the unflagged default route")
        if route != FULL_PREFIX_ROUTE:
            fallback_reasons.append(
                "unknown compact transport route selected full-prefix"
            )
    elif source_kind != TARGET_MARKDOWN_TRANSPORT_KIND:
        fallback_reasons.append(
            "candidate compact transport supports only target-markdown inputs"
        )
    elif packet_result.get("decision") != "packet":
        fallback_reasons.extend(
            [
                "candidate compact transport packet was refused; full originals retained",
                *packet_result.get("reasons", []),
            ]
        )
    else:
        try:
            canonical_requests = _candidate_markdown_tuple(requests)
        except PacketRefused as error:
            fallback_reasons.append(str(error))
        else:
            packet = packet_result
            packet_full_paths = packet.get("full_read_paths")
            if packet_full_paths != full_read_paths:
                fallback_reasons.append(
                    "candidate compact transport original-read tuple is incomplete or ambiguous"
                )
            elif supplied_paths and supplied_paths != full_read_paths:
                fallback_reasons.append(
                    "candidate compact transport caller originals differ from the verified full-read tuple"
                )
            else:
                return _transport_envelope(
                    requested_route=requested_route,
                    route=COMPACT_TRANSPORT_ROUTE,
                    decision="packet",
                    source_kind=source_kind,
                    commit=commit,
                    requests=canonical_requests,
                    protocol=protocol,
                    full_read_paths=full_read_paths,
                    original_bytes=originals,
                    reasons=[],
                    packet=packet,
                )

    return _transport_envelope(
        requested_route=requested_route,
        route=FULL_PREFIX_ROUTE,
        decision=FULL_PREFIX_ROUTE,
        source_kind=source_kind,
        commit=commit,
        requests=requests,
        protocol=protocol,
        full_read_paths=full_read_paths,
        original_bytes=originals,
        reasons=fallback_reasons,
    )


def verify_transport_manifest(
    root: Path,
    commit: str,
    requests: Sequence[str],
    manifest: Any,
    *,
    route: str = FULL_PREFIX_ROUTE,
    source_kind: str = TARGET_MARKDOWN_TRANSPORT_KIND,
    original_paths: Sequence[str] = (),
    toolkit_root: Path | None = None,
) -> dict[str, Any]:
    """Recompute the exact candidate manifest after recovery or retain full reads."""
    expected = build_transport_manifest(
        root,
        commit,
        requests,
        route=route,
        source_kind=source_kind,
        original_paths=original_paths,
        toolkit_root=toolkit_root,
    )
    if expected["decision"] != "packet":
        return expected
    if manifest == expected:
        return expected
    fallback = build_transport_manifest(
        root,
        commit,
        requests,
        route=FULL_PREFIX_ROUTE,
        source_kind=source_kind,
        original_paths=expected["full_read_paths"],
        toolkit_root=toolkit_root,
    )
    fallback["requested_route"] = route
    fallback["reasons"] = [
        "candidate compact transport manifest differs from recomputed pinned bytes",
        *fallback["reasons"],
    ]
    return fallback


def _emit(payload: Any) -> None:
    sys.stdout.write(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    )
    sys.stdout.write("\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name in ("prefix", "full-prefix", "protocol"):
        prefix = subparsers.add_parser(name)
        prefix.add_argument("--toolkit-root", type=Path)
    for name in ("build", "verify"):
        command = subparsers.add_parser(name)
        command.add_argument("--root", type=Path, required=True)
        command.add_argument("--commit", required=True)
        command.add_argument("--request", action="append", required=True)
    for name in ("transport-build", "transport-verify"):
        command = subparsers.add_parser(name)
        command.add_argument("--root", type=Path, required=True)
        command.add_argument("--commit", required=True)
        command.add_argument("--request", action="append", required=True)
        command.add_argument("--route", default=FULL_PREFIX_ROUTE)
        command.add_argument("--source-kind", default=TARGET_MARKDOWN_TRANSPORT_KIND)
        command.add_argument("--original-path", action="append", default=[])
        command.add_argument("--toolkit-root", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    if arguments.command in {"prefix", "full-prefix", "protocol"}:
        try:
            if arguments.command == "prefix":
                sys.stdout.write(stable_worker_prefix(arguments.toolkit_root))
            else:
                data = (
                    full_worker_prefix(arguments.toolkit_root)
                    if arguments.command == "full-prefix"
                    else protocol_bytes(arguments.toolkit_root)
                )
                sys.stdout.flush()
                sys.stdout.buffer.write(data)
            return 0
        except PacketRefused as error:
            _emit({"decision": "blocked", "reasons": [str(error)]})
            return 2
    if arguments.command == "build":
        payload = build_or_refuse(arguments.root, arguments.commit, arguments.request)
    elif arguments.command == "verify":
        try:
            incoming = json.load(sys.stdin)
        except (json.JSONDecodeError, OSError) as error:
            payload = verify_packet(
                arguments.root, arguments.commit, arguments.request, None
            )
            payload["reasons"] = [f"packet stdin is invalid: {error}"]
        else:
            payload = verify_packet(
                arguments.root, arguments.commit, arguments.request, incoming
            )
    elif arguments.command == "transport-build":
        payload = build_transport_manifest(
            arguments.root,
            arguments.commit,
            arguments.request,
            route=arguments.route,
            source_kind=arguments.source_kind,
            original_paths=arguments.original_path,
            toolkit_root=arguments.toolkit_root,
        )
    else:
        try:
            incoming = json.load(sys.stdin)
        except (json.JSONDecodeError, OSError) as error:
            incoming = None
            parse_reason = f"transport manifest stdin is invalid: {error}"
        else:
            parse_reason = ""
        payload = verify_transport_manifest(
            arguments.root,
            arguments.commit,
            arguments.request,
            incoming,
            route=arguments.route,
            source_kind=arguments.source_kind,
            original_paths=arguments.original_path,
            toolkit_root=arguments.toolkit_root,
        )
        if parse_reason:
            payload["reasons"] = [parse_reason, *payload["reasons"]]
    _emit(payload)
    return (
        0
        if payload.get("decision") in {"packet", "full-read", FULL_PREFIX_ROUTE}
        else 2
    )


if __name__ == "__main__":
    raise SystemExit(main())
