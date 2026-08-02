"""Pure contracts behind the compact start-impl execution kernel.

This module does not import lineage and does not call a host adapter. It only
compiles planned data and validates receipts; the orchestrator remains the
only component that appends graph events or observes host dispatch.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


QUALITY_RECEIPT_SCHEMA = "start-impl/quality-gate-receipt/v1"
ROUND_MANIFEST_SCHEMA = "start-impl/round-manifest/v1"
WORKER_BRIEF_SCHEMA = "start-impl/worker-brief/v1"
WORKSTREAM_HANDOFF_SCHEMA = "start-impl/workstream-handoff/v1"
ATTEMPT_FILE_ATTRIBUTION_SCHEMA = "start-impl/attempt-file-attribution/v2"
LOCAL_READY_LAUNCH_REQUEST_SCHEMA = "start-impl/local-ready-launch-request/v1"
LOCAL_READY_PROCESS_RECEIPT_SCHEMA = "start-impl/local-ready-process-receipt/v1"
SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")
GIT_COMMIT_PATTERN = re.compile(r"[0-9a-f]{7,64}\Z")
GIT_REF_PATTERN = re.compile(r"git:[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
GIT_TREE_PATTERN = re.compile(r"git-tree:[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")
TREE_REF_PATTERN = re.compile(r"tree:sha256:[0-9a-f]{64}\Z")
REPOSITORY_ID_PATTERN = re.compile(r"[a-z][a-z0-9_-]{2,127}\Z")
CARD_ID_PATTERN = re.compile(r"IMPL-[1-9][0-9]*\Z")
WORKSTREAM_ID_PATTERN = re.compile(r"[A-Z][A-Z0-9_-]{0,31}\Z")
EVIDENCE_KIND_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,63}\Z")
RECORD_EVIDENCE_KEY_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,95}\Z")
RECORD_EVIDENCE_HEADER_PATTERN = re.compile(
    r"<!-- start-impl-record-evidence: "
    r"(?P<card_id>IMPL-[1-9][0-9]*)/(?P<key>[a-z][a-z0-9_]{0,95}) -->\Z"
)
RECORD_EVIDENCE_OPENING_FENCE_PATTERN = re.compile(r"(?P<fence>`{3,}|~{3,})[^\r\n]*\Z")
GUIDE_SOURCE_REF_PATTERN = re.compile(
    r"git:(?P<commit>[0-9a-f]{40}(?:[0-9a-f]{24})?):(?P<path>[^\x00:\r\n]+)\Z"
)
GUIDE_CARD_HEADING_PATTERN = re.compile(
    r"^###\s+(?P<card_id>IMPL-[1-9][0-9]*)(?::|\s|$)"
)
GUIDE_DOD_HEADING_PATTERN = re.compile(r"^####\s+Definition of Done\s*\Z", re.I)
GUIDE_HEADING_PATTERN = re.compile(r"^#{1,4}\s+\S")
GUIDE_CHECKBOX_PATTERN = re.compile(r"^ {0,3}[-*+]\s+\[[ xX]\]\s+(?P<text>\S.*)\Z")
GUIDE_FENCE_PATTERN = re.compile(r"^ {0,3}(?P<fence>`{3,}|~{3,})")
RECORD_REQUIRED_MARKER = "**(record-required)**"
MAX_JSON_INPUT_BYTES = 64 * 1024
MAX_REF_SET_ENTRIES = 32
MAX_REF_IDENTIFIER_BYTES = 256
MAX_QUALITY_ARGV_ITEMS = 32
MAX_QUALITY_ARGV_TOKEN_BYTES = 1_000
MAX_QUALITY_ARGV_BYTES = 8_000
MAX_ENVIRONMENT_ITEMS = 32
MAX_ENVIRONMENT_KEY_BYTES = 128
MAX_ENVIRONMENT_VALUE_BYTES = 1_000
MAX_ENVIRONMENT_BYTES = 8_000
MAX_CHANGED_SURFACE_ITEMS = 128
MAX_CHANGED_SURFACE_PATH_BYTES = 512
MAX_CHANGED_SURFACE_BYTES = 16_000
MAX_CROSS_CUTTING_REASON_BYTES = 2_000
MAX_DURATION_MS = 31 * 24 * 60 * 60 * 1_000
MAX_MANIFEST_WORKSTREAMS = 32
MAX_MANIFEST_CARD_IDS_PER_WORKSTREAM = 16
MAX_MANIFEST_CARD_IDS = 128
MAX_MANIFEST_OWNERSHIP_ITEMS = 128
MAX_MANIFEST_OWNERSHIP_PATH_BYTES = 512
MAX_MANIFEST_OWNERSHIP_BYTES = 16_000
MAX_MANIFEST_DEPENDENCIES = 31
MAX_MANIFEST_IDENTIFIER_BYTES = 32
MAX_MANIFEST_IDENTIFIER_LIST_BYTES = 1_024
MAX_WORKER_CARD_ITEMS = 16
MAX_ATTEMPT_IDENTIFIER_BYTES = 256
MAX_ATTEMPT_CASE_IDS = 16
MAX_ATTEMPT_CASE_ID_BYTES = 256
MAX_ATTEMPT_STATEMENT_BYTES = 2_000
MAX_CARD_TEXT_BYTES = 12_000
MAX_EVIDENCE_VALUE_BYTES = 2_000
MAX_EVIDENCE_ITEMS = 16
MAX_EVIDENCE_BYTES = 8_000
MAX_OWNERSHIP_ITEMS = 128
MAX_OWNERSHIP_BYTES = 16_000
MAX_QUALITY_COMMAND_BYTES = 1_000
MAX_QUALITY_COMMANDS = 16
MAX_QUALITY_PLAN_BYTES = 8_000
MAX_OUTPUT_ITEM_BYTES = 1_000
MAX_OUTPUT_ITEMS = 16
MAX_OUTPUT_BYTES = 4_000
MAX_LEDGER_RULE_BYTES = 1_000
MAX_WORKER_BRIEF_BYTES = 32_000
MAX_HANDOFF_CARDS = 16
MAX_HANDOFF_SCOPE_ITEMS = 128
MAX_HANDOFF_SCOPE_BYTES = 16_000
MAX_HANDOFF_CROSS_FILE_ITEMS = 64
MAX_HANDOFF_CROSS_FILE_TEXT_BYTES = 4_000
MAX_HANDOFF_EVIDENCE_ITEMS = 32
MAX_HANDOFF_EVIDENCE_OUTPUT_BYTES = 8_000
MAX_RECORD_REQUIRED_ITEMS = 64
MAX_RECORD_REQUIRED_KEY_BYTES = 96
MAX_RECORD_EVIDENCE_FENCED_BYTES = 8_000
MAX_GUIDE_BYTES = 512 * 1024
MAX_GUIDE_RECORD_TEXT_BYTES = 4_000
MAX_LOCAL_READY_LAUNCHES = MAX_MANIFEST_WORKSTREAMS
MAX_LOCAL_READY_ARGV_ITEMS = 64
MAX_LOCAL_READY_ARGV_TOKEN_BYTES = 4_096
MAX_LOCAL_READY_ARGV_BYTES = 16_000
MAX_LOCAL_READY_WORKTREE_BYTES = 4_096

_SHELL_COMMAND_NAMES = frozenset(
    {
        "bash",
        "cmd",
        "cmd.exe",
        "csh",
        "dash",
        "fish",
        "ksh",
        "powershell",
        "powershell.exe",
        "pwsh",
        "pwsh.exe",
        "sh",
        "tcsh",
        "zsh",
    }
)


class ContractError(ValueError):
    """Raised when planning or receipt data is unsafe to use."""


def canonical_json(value: object) -> str:
    """Serialize data once for all digest and payload calculations."""

    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _request_within_budget(value: object, label: str) -> None:
    """Reject a compiler request before unbounded structure work begins."""

    try:
        size = len(canonical_json(value).encode("utf-8"))
    except (TypeError, ValueError, RecursionError) as error:
        raise ContractError(f"{label} must be JSON-serializable") from error
    if size > MAX_JSON_INPUT_BYTES:
        raise ContractError(f"{label} exceeds {MAX_JSON_INPUT_BYTES} UTF-8 bytes")


def sha256_digest(value: object) -> str:
    """Return the explicit digest spelling for canonical data."""

    encoded = canonical_json(value).encode("utf-8")
    return f"sha256:{hashlib.sha256(encoded).hexdigest()}"


def _mapping(value: object, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or not all(isinstance(key, str) for key in value):
        raise ContractError(f"{label} must be an object with string keys")
    return value


def _exact_keys(
    value: object,
    label: str,
    *,
    required: set[str],
    optional: set[str] | None = None,
) -> Mapping[str, Any]:
    mapping = _mapping(value, label)
    allowed = required | (optional or set())
    missing = sorted(required - set(mapping))
    unknown = sorted(set(mapping) - allowed)
    if missing:
        raise ContractError(f"{label} missing required field(s): {', '.join(missing)}")
    if unknown:
        raise ContractError(f"{label} has unknown field(s): {', '.join(unknown)}")
    return mapping


def _string(value: object, label: str, *, limit: int | None = None) -> str:
    if not isinstance(value, str):
        raise ContractError(f"{label} must be a string")
    normalized = unicodedata.normalize("NFC", value)
    if not normalized or normalized != normalized.strip() or "\x00" in normalized:
        raise ContractError(f"{label} must be a non-empty, trimmed string")
    if limit is not None and len(normalized.encode("utf-8")) > limit:
        raise ContractError(f"{label} exceeds {limit} UTF-8 bytes")
    return normalized


def _strings(
    value: object, label: str, *, minimum: int = 0, limit: int | None = None
) -> list[str]:
    if not isinstance(value, list):
        raise ContractError(f"{label} must be an array")
    items = [
        _string(item, f"{label}[{index}]", limit=limit)
        for index, item in enumerate(value)
    ]
    if len(items) < minimum:
        raise ContractError(f"{label} must contain at least {minimum} item(s)")
    if len(set(items)) != len(items):
        raise ContractError(f"{label} must not contain duplicates")
    return items


def _bounded_items(
    items: Sequence[str],
    label: str,
    *,
    maximum_items: int,
    maximum_bytes: int,
) -> list[str]:
    """Refuse an allowed list that would smuggle a full procedure into a brief."""

    if len(items) > maximum_items:
        raise ContractError(f"{label} exceeds {maximum_items} item(s)")
    total = sum(len(item.encode("utf-8")) for item in items)
    if total > maximum_bytes:
        raise ContractError(f"{label} exceeds {maximum_bytes} UTF-8 bytes")
    return list(items)


def _digest(value: object, label: str) -> str:
    rendered = _string(value, label)
    if not SHA256_PATTERN.fullmatch(rendered):
        raise ContractError(f"{label} must be a sha256 digest")
    return rendered


def _path(value: object, label: str) -> str:
    rendered = _string(value, label)
    parsed = Path(rendered)
    if parsed.is_absolute() or ".." in parsed.parts or rendered == ".":
        raise ContractError(f"{label} must be a repository-relative path")
    return parsed.as_posix()


def canonical_ref_set(
    value: object, label: str = "snapshot_ref_set"
) -> list[dict[str, str]]:
    """Validate and order one exact V4-style repository/component ref set."""

    if not isinstance(value, list) or not value:
        raise ContractError(f"{label} must be a non-empty array")
    if len(value) > MAX_REF_SET_ENTRIES:
        raise ContractError(f"{label} exceeds {MAX_REF_SET_ENTRIES} item(s)")
    entries: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(value):
        entry = _exact_keys(
            raw,
            f"{label}[{index}]",
            required={"repo_id", "component", "head", "tree", "content_digest"},
        )
        repo_id = _string(
            entry["repo_id"],
            f"{label}[{index}].repo_id",
            limit=MAX_REF_IDENTIFIER_BYTES,
        )
        if not REPOSITORY_ID_PATTERN.fullmatch(repo_id):
            raise ContractError(f"{label}[{index}].repo_id must be a V4 repository id")
        component = _string(
            entry["component"],
            f"{label}[{index}].component",
            limit=MAX_REF_IDENTIFIER_BYTES,
        )
        if (
            component in {".", ".."}
            or component.startswith("/")
            or ".." in component.split("/")
        ):
            raise ContractError(f"{label}[{index}].component must be a V4 component")
        head = _string(entry["head"], f"{label}[{index}].head")
        if not (SHA256_PATTERN.fullmatch(head) or GIT_REF_PATTERN.fullmatch(head)):
            raise ContractError(f"{label}[{index}].head must be an immutable V4 ref")
        tree = _string(entry["tree"], f"{label}[{index}].tree")
        if not (TREE_REF_PATTERN.fullmatch(tree) or GIT_TREE_PATTERN.fullmatch(tree)):
            raise ContractError(f"{label}[{index}].tree must be an immutable V4 tree")
        content_digest = _digest(
            entry["content_digest"], f"{label}[{index}].content_digest"
        )
        identity = (repo_id, component)
        if identity in seen:
            raise ContractError(
                f"{label} repeats repository/component {repo_id}/{component}"
            )
        seen.add(identity)
        entries.append(
            {
                "repo_id": repo_id,
                "component": component,
                "head": head,
                "tree": tree,
                "content_digest": content_digest,
            }
        )
    return sorted(entries, key=lambda item: (item["repo_id"], item["component"]))


def _handoff_path(value: object, label: str) -> str:
    """Reject a path that needs canonicalization before it can be compared."""

    rendered = _string(value, label, limit=MAX_CHANGED_SURFACE_PATH_BYTES)
    canonical = _path(rendered, label)
    if rendered != canonical:
        raise ContractError(
            f"{label}: malformed: use the canonical repository-relative path"
        )
    return canonical


def _handoff_paths(
    value: object,
    label: str,
    *,
    minimum: int = 0,
    maximum_items: int = MAX_HANDOFF_SCOPE_ITEMS,
    maximum_bytes: int = MAX_HANDOFF_SCOPE_BYTES,
) -> list[str]:
    """Read an ordered path list without repairing its order or spelling."""

    if not isinstance(value, list):
        raise ContractError(f"{label}: malformed: must be an array")
    if len(value) < minimum:
        raise ContractError(
            f"{label}: malformed: must contain at least {minimum} item(s)"
        )
    paths = [
        _handoff_path(item, f"{label}[{index}]") for index, item in enumerate(value)
    ]
    _bounded_items(
        paths,
        label,
        maximum_items=maximum_items,
        maximum_bytes=maximum_bytes,
    )
    if len(set(paths)) != len(paths):
        raise ContractError(f"{label}: malformed: must not contain duplicates")
    if paths != sorted(paths):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return paths


def _raw_git_path(value: object, label: str) -> str:
    """Validate one Git-diff path without NFC-normalizing its byte spelling."""

    if not isinstance(value, str) or not value or "\x00" in value:
        raise ContractError(f"{label}: malformed: must be a non-empty Git path")
    try:
        length = len(value.encode("utf-8"))
    except UnicodeEncodeError as error:
        raise ContractError(f"{label}: malformed: must be valid UTF-8") from error
    if length > MAX_CHANGED_SURFACE_PATH_BYTES:
        raise ContractError(
            f"{label}: malformed: exceeds {MAX_CHANGED_SURFACE_PATH_BYTES} UTF-8 bytes"
        )
    parsed = Path(value)
    if parsed.is_absolute() or ".." in parsed.parts or value == ".":
        raise ContractError(f"{label}: malformed: must be a repository-relative path")
    if parsed.as_posix() != value:
        raise ContractError(
            f"{label}: malformed: must use the exact Git repository-relative spelling"
        )
    return value


def _raw_git_paths(
    value: object,
    label: str,
    *,
    minimum: int = 0,
) -> list[str]:
    """Keep Git's raw UTF-8 names distinct from normalized brief paths."""

    if not isinstance(value, list):
        raise ContractError(f"{label}: malformed: must be an array")
    if len(value) < minimum:
        raise ContractError(
            f"{label}: malformed: must contain at least {minimum} item(s)"
        )
    paths = [
        _raw_git_path(item, f"{label}[{index}]") for index, item in enumerate(value)
    ]
    _bounded_items(
        paths,
        label,
        maximum_items=MAX_HANDOFF_SCOPE_ITEMS,
        maximum_bytes=MAX_HANDOFF_SCOPE_BYTES,
    )
    if len(set(paths)) != len(paths):
        raise ContractError(f"{label}: malformed: must not contain duplicates")
    if paths != sorted(paths):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted without path normalization"
        )
    return paths


def _raw_text(value: object, label: str, *, limit: int) -> str:
    """Accept preserved report text without Unicode normalization or trimming."""

    if not isinstance(value, str) or not value or "\x00" in value:
        raise ContractError(f"{label}: malformed: must be non-empty text")
    try:
        length = len(value.encode("utf-8"))
    except UnicodeEncodeError as error:
        raise ContractError(f"{label}: malformed: must be valid UTF-8") from error
    if length > limit:
        raise ContractError(f"{label}: malformed: exceeds {limit} UTF-8 bytes")
    return value


def _record_evidence_key(value: object, label: str) -> str:
    key = _string(value, label, limit=MAX_RECORD_REQUIRED_KEY_BYTES)
    if not RECORD_EVIDENCE_KEY_PATTERN.fullmatch(key):
        raise ContractError(
            f"{label}: malformed: must be a lower_snake_case report evidence key"
        )
    return key


def _record_required_keys(value: object, label: str) -> list[str]:
    """Read stable report-local keys for one card's record-required DoD items."""

    keys = _strings(value, label, limit=MAX_RECORD_REQUIRED_KEY_BYTES)
    if len(keys) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(
            f"{label}: malformed: exceeds {MAX_RECORD_REQUIRED_ITEMS} item(s)"
        )
    for index, key in enumerate(keys):
        _record_evidence_key(key, f"{label}[{index}]")
    if keys != sorted(keys):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return keys


def _source_bound_guide(value: object, label: str) -> dict[str, str]:
    """Validate one immutable guide binding without reading a working-tree path."""

    raw = _exact_keys(
        value,
        label,
        required={"artifact_id", "digest", "source_ref"},
    )
    source_ref = _string(raw["source_ref"], f"{label}.source_ref", limit=4_096)
    match = GUIDE_SOURCE_REF_PATTERN.fullmatch(source_ref)
    if match is None:
        raise ContractError(
            f"{label}.source_ref: malformed: must be git:<full-commit>:<relative-path>"
        )
    source_path = Path(match.group("path"))
    if (
        source_path.is_absolute()
        or any(part in {"", ".", ".."} for part in source_path.parts)
        or source_path.as_posix().startswith(".git/")
    ):
        raise ContractError(
            f"{label}.source_ref: malformed: must name a safe repository-relative path"
        )
    return {
        "artifact_id": _string(raw["artifact_id"], f"{label}.artifact_id", limit=256),
        "digest": _digest(raw["digest"], f"{label}.digest"),
        "source_ref": source_ref,
    }


def _canonical_guide_dod_text(lines: Sequence[str]) -> str:
    """Preserve words while making a wrapped Markdown checkbox deterministic."""

    return " ".join(part.strip() for part in lines if part.strip())


def _record_marker_outside_inline_code(text: str) -> tuple[bool, str]:
    """Find and remove only real Markdown markers, never a documented example."""

    found = False
    rendered: list[str] = []
    index = 0
    while index < len(text):
        if text[index] != "`":
            next_tick = text.find("`", index)
            end = len(text) if next_tick == -1 else next_tick
            segment = text[index:end]
            if RECORD_REQUIRED_MARKER in segment:
                found = True
                segment = segment.replace(RECORD_REQUIRED_MARKER, "")
            rendered.append(segment)
            index = end
            continue
        end_tick = index
        while end_tick < len(text) and text[end_tick] == "`":
            end_tick += 1
        fence = text[index:end_tick]
        close = text.find(fence, end_tick)
        if close == -1:
            rendered.append(fence)
            index = end_tick
            continue
        rendered.append(text[index : close + len(fence)])
        index = close + len(fence)
    return found, "".join(rendered)


def _guide_lines_without_fences(text: str) -> list[str]:
    """Return Markdown lines outside fenced examples and code blocks only."""

    result: list[str] = []
    active_fence: tuple[str, int] | None = None
    for line in text.splitlines():
        if active_fence is not None:
            character, minimum = active_fence
            if re.fullmatch(
                rf" {{0,3}}{re.escape(character)}{{{minimum},}}[ \t]*", line
            ):
                active_fence = None
            continue
        opening = GUIDE_FENCE_PATTERN.match(line)
        if opening is not None:
            fence = opening.group("fence")
            active_fence = (fence[0], len(fence))
            continue
        result.append(line)
    return result


def _guide_record_identity(item: Mapping[str, object]) -> tuple[str, int]:
    """Read the already-validated card/checkbox identity of one derived row."""

    card_id = item["card_id"]
    ordinal = item["ordinal"]
    assert isinstance(card_id, str)
    assert isinstance(ordinal, int) and not isinstance(ordinal, bool)
    return card_id, ordinal


def parse_guide_record_required(
    guide_bytes: bytes,
    selected_cards: Sequence[str],
) -> list[dict[str, object]]:
    """Derive marked DoD obligations from immutable guide bytes only.

    The parser intentionally has no filesystem or Git dependency.  A caller must
    first resolve and digest-check an immutable blob, then pass only those bytes
    here.  It accepts checkbox bullets beneath a card's ``Definition of Done``
    heading, ignores normal prose and fenced examples, and derives a stable key
    from the checkbox ordinal. It inspects every guide-card marker only to keep
    collision keys stable when a later caller selects a subset of cards; it
    emits obligations for selected cards alone.
    """

    if len(guide_bytes) > MAX_GUIDE_BYTES:
        raise ContractError(
            f"guide bytes exceed {MAX_GUIDE_BYTES} bytes before marker parsing"
        )
    try:
        source = guide_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ContractError("guide bytes are not valid UTF-8 Markdown") from error
    selected = list(selected_cards)
    if not selected:
        raise ContractError("guide selected cards must be non-empty")
    if len(set(selected)) != len(selected):
        raise ContractError("guide selected cards must not contain duplicates")
    for index, card_id in enumerate(selected):
        if not isinstance(card_id, str) or not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(
                f"guide selected cards[{index}] must be an IMPL card id"
            )
    selected_set = set(selected)
    seen_cards: set[str] = set()
    seen_selected: set[str] = set()
    all_requirements: list[dict[str, object]] = []
    current_card: str | None = None
    in_dod = False
    ordinal = 0
    pending: list[str] | None = None

    def finish_item() -> None:
        nonlocal pending
        if pending is None or current_card is None:
            pending = None
            return
        text = _canonical_guide_dod_text(pending)
        pending = None
        marked, text = _record_marker_outside_inline_code(text)
        if not marked:
            return
        text = _canonical_guide_dod_text([text])
        if not text:
            raise ContractError(
                f"guide {current_card} DoD ordinal {ordinal}: record-required marker needs text"
            )
        if len(text.encode("utf-8")) > MAX_GUIDE_RECORD_TEXT_BYTES:
            raise ContractError(
                f"guide {current_card} DoD ordinal {ordinal}: text exceeds "
                f"{MAX_GUIDE_RECORD_TEXT_BYTES} UTF-8 bytes"
            )
        all_requirements.append(
            {
                "card_id": current_card,
                "ordinal": ordinal,
                "text": text,
                "text_fingerprint": f"sha256:{hashlib.sha256(text.encode('utf-8')).hexdigest()}",
            }
        )

    for line in _guide_lines_without_fences(source):
        card_heading = GUIDE_CARD_HEADING_PATTERN.match(line)
        if card_heading is not None:
            finish_item()
            current_card = card_heading.group("card_id")
            if current_card in seen_cards:
                raise ContractError(
                    f"guide cards: duplicate card heading {current_card}"
                )
            seen_cards.add(current_card)
            if current_card in selected_set:
                seen_selected.add(current_card)
            in_dod = False
            ordinal = 0
            continue
        if current_card is None:
            continue
        if GUIDE_DOD_HEADING_PATTERN.fullmatch(line):
            finish_item()
            in_dod = True
            ordinal = 0
            continue
        if GUIDE_HEADING_PATTERN.match(line):
            finish_item()
            in_dod = False
            continue
        if not in_dod:
            continue
        checkbox = GUIDE_CHECKBOX_PATTERN.fullmatch(line)
        if checkbox is not None:
            finish_item()
            ordinal += 1
            pending = [checkbox.group("text")]
            continue
        if pending is not None and (not line.strip() or line.startswith((" ", "\t"))):
            pending.append(line)
    finish_item()
    missing_cards = sorted(selected_set - seen_selected)
    if missing_cards:
        raise ContractError(
            "guide selected cards are absent from immutable guide bytes: "
            + ", ".join(missing_cards)
        )
    by_ordinal: dict[int, list[dict[str, object]]] = {}
    for requirement in all_requirements:
        item_ordinal = requirement["ordinal"]
        assert isinstance(item_ordinal, int)
        by_ordinal.setdefault(item_ordinal, []).append(requirement)
    for item_ordinal, group in by_ordinal.items():
        if len(group) == 1:
            group[0]["key"] = f"guide_marker_dod_{item_ordinal:02d}"
            continue
        for requirement in group:
            record_card_id = requirement["card_id"]
            fingerprint = requirement["text_fingerprint"]
            assert isinstance(record_card_id, str)
            assert isinstance(fingerprint, str)
            card_token = record_card_id.casefold().replace("-", "_")
            group_suffix = fingerprint.removeprefix("sha256:")[:12]
            requirement["key"] = (
                f"guide_marker_{card_token}_dod_{item_ordinal:02d}_{group_suffix}"
            )
    keys = [str(item["key"]) for item in all_requirements]
    if len(set(keys)) != len(keys):
        raise ContractError(
            "guide record-required markers derive duplicate report keys"
        )
    selected_requirements = [
        item for item in all_requirements if item["card_id"] in selected_set
    ]
    if len(selected_requirements) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(
            f"guide record-required markers exceed {MAX_RECORD_REQUIRED_ITEMS} item(s)"
        )
    return sorted(selected_requirements, key=_guide_record_identity)


def _guide_record_declarations(value: object, label: str) -> list[dict[str, object]]:
    """Validate the operator's bounded declaration that must match parsed DoD bytes."""

    if not isinstance(value, list):
        raise ContractError(f"{label} must be an array")
    if len(value) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(f"{label} exceeds {MAX_RECORD_REQUIRED_ITEMS} item(s)")
    declarations: list[dict[str, object]] = []
    identities: set[tuple[str, int]] = set()
    keys: set[str] = set()
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"{label}[{index}]",
            required={"card_id", "ordinal", "text", "text_fingerprint", "key"},
        )
        card_id = _string(item["card_id"], f"{label}[{index}].card_id", limit=32)
        if not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(f"{label}[{index}].card_id must be an IMPL card id")
        ordinal = item["ordinal"]
        if (
            not isinstance(ordinal, int)
            or isinstance(ordinal, bool)
            or ordinal < 1
            or ordinal > 999
        ):
            raise ContractError(
                f"{label}[{index}].ordinal must be an integer from 1 to 999"
            )
        text = _canonical_guide_dod_text(
            [
                _string(
                    item["text"],
                    f"{label}[{index}].text",
                    limit=MAX_GUIDE_RECORD_TEXT_BYTES,
                )
            ]
        )
        text_fingerprint = _digest(
            item["text_fingerprint"], f"{label}[{index}].text_fingerprint"
        )
        key = _record_evidence_key(item["key"], f"{label}[{index}].key")
        identity = (card_id, ordinal)
        if identity in identities or key in keys:
            raise ContractError(
                f"{label}: duplicate declaration for {card_id}/{ordinal} or key {key}"
            )
        identities.add(identity)
        keys.add(key)
        declarations.append(
            {
                "card_id": card_id,
                "ordinal": ordinal,
                "text": text,
                "text_fingerprint": text_fingerprint,
                "key": key,
            }
        )
    return sorted(
        declarations,
        key=_guide_record_identity,
    )


def reconcile_guide_record_required(
    derived: Sequence[Mapping[str, object]],
    declarations: object,
    *,
    selected_cards: Sequence[str],
) -> list[dict[str, object]]:
    """Require a one-to-one declaration for every parsed guide marker."""

    declared = _guide_record_declarations(declarations, "record_required")
    selected = set(selected_cards)
    parsed = [dict(item) for item in derived]
    by_identity = {_guide_record_identity(item): item for item in parsed}
    by_card = {
        card_id: [item for item in parsed if item["card_id"] == card_id]
        for card_id in selected
    }
    for declaration in declared:
        card_id, ordinal = _guide_record_identity(declaration)
        text = str(declaration["text"])
        if card_id not in selected:
            raise ContractError(
                f"record_required: wrong-card declaration {card_id}/{ordinal} is not selected"
            )
        expected = by_identity.get((card_id, ordinal))
        if expected is None:
            if any(item["text"] == text for item in by_card.get(card_id, [])):
                raise ContractError(
                    f"record_required: wrong-ordinal declaration {card_id}/{ordinal}"
                )
            if any(item["text"] == text for item in parsed):
                raise ContractError(
                    f"record_required: wrong-card declaration {card_id}/{ordinal}"
                )
            raise ContractError(
                f"record_required: orphan declaration {card_id}/{ordinal}"
            )
        if declaration["text"] != expected["text"]:
            raise ContractError(
                f"record_required: text-drift declaration {card_id}/{ordinal}"
            )
        if declaration["text_fingerprint"] != expected["text_fingerprint"]:
            raise ContractError(
                f"record_required: text-fingerprint-drift declaration {card_id}/{ordinal}"
            )
        if declaration["key"] != expected["key"]:
            raise ContractError(
                f"record_required: key-drift declaration {card_id}/{ordinal}"
            )
    declared_identities = {_guide_record_identity(item) for item in declared}
    missing = [
        item
        for item in parsed
        if _guide_record_identity(item) not in declared_identities
    ]
    if missing:
        item = missing[0]
        raise ContractError(
            f"record_required: missing declaration {item['card_id']}/{item['ordinal']}"
        )
    return parsed


def _parse_fenced_record_evidence(value: object, label: str) -> dict[str, str]:
    """Validate one exact Markdown block without rewriting its captured output.

    The stable HTML marker binds one report-local key to one card.  A caller that
    needs to paste Markdown fences in the captured output must use a longer outer
    fence (for example four backticks around an inner triple-backtick block).
    """

    fenced_output = _raw_text(value, label, limit=MAX_RECORD_EVIDENCE_FENCED_BYTES)
    if "\r" in fenced_output:
        raise ContractError(f"{label}: malformed: must use LF line endings")
    lines = fenced_output.split("\n")
    if len(lines) < 4:
        raise ContractError(
            f"{label}: missing_fenced_output: requires marker, opening fence, output, and closing fence"
        )
    header = RECORD_EVIDENCE_HEADER_PATTERN.fullmatch(lines[0])
    if header is None:
        raise ContractError(
            f"{label}: malformed: first line must bind start-impl record evidence"
        )
    opening = RECORD_EVIDENCE_OPENING_FENCE_PATTERN.fullmatch(lines[1])
    if opening is None:
        raise ContractError(
            f"{label}: missing_fenced_output: second line must be a Markdown fence"
        )
    fence = opening.group("fence")
    fence_character = fence[0]
    closing = re.compile(rf"{re.escape(fence_character)}{{{len(fence)},}}[ \t]*\Z")
    if closing.fullmatch(lines[-1]) is None:
        raise ContractError(
            f"{label}: missing_fenced_output: final line must close the opening fence"
        )
    body = lines[2:-1]
    if not any(line.strip() for line in body):
        raise ContractError(
            f"{label}: empty_record_evidence: fenced output must contain actual text"
        )
    if any(closing.fullmatch(line) is not None for line in body):
        raise ContractError(
            f"{label}: malformed: captured Markdown fence closes before the final line; use a longer outer fence"
        )
    return {
        "card_id": header.group("card_id"),
        "key": header.group("key"),
        "fenced_output": fenced_output,
    }


def _path_is_within(path: str, scope: str) -> bool:
    return path == scope or path.startswith(f"{scope}/")


def _handoff_guide(value: object, label: str) -> dict[str, str]:
    raw = _exact_keys(value, label, required={"artifact_id", "digest"})
    return {
        "artifact_id": _string(raw["artifact_id"], f"{label}.artifact_id", limit=256),
        "digest": _digest(raw["digest"], f"{label}.digest"),
    }


def _handoff_base(value: object, label: str) -> dict[str, object]:
    raw = _exact_keys(value, label, required={"git_commit", "ref_set"})
    git_commit = _string(raw["git_commit"], f"{label}.git_commit")
    if not GIT_COMMIT_PATTERN.fullmatch(git_commit):
        raise ContractError(f"{label}.git_commit: malformed: must be a Git commit hash")
    ref_set = canonical_ref_set(raw["ref_set"], f"{label}.ref_set")
    if raw["ref_set"] != ref_set:
        raise ContractError(
            f"{label}.ref_set: malformed: must be canonical and sorted; retry without normalization"
        )
    return {
        "git_commit": git_commit,
        "ref_set": ref_set,
        "ref_set_digest": sha256_digest(ref_set),
    }


def _handoff_card_ids(value: object, label: str) -> list[str]:
    values = _strings(value, label, minimum=1, limit=MAX_MANIFEST_IDENTIFIER_BYTES)
    _bounded_items(
        values,
        label,
        maximum_items=MAX_HANDOFF_CARDS,
        maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
    )
    for index, identifier in enumerate(values):
        if not CARD_ID_PATTERN.fullmatch(identifier):
            raise ContractError(f"{label}[{index}]: malformed: must be an IMPL card id")
    if values != sorted(values):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return values


def _handoff_evidence_kinds(value: object, label: str) -> list[str]:
    values = _strings(value, label, minimum=1, limit=64)
    _bounded_items(
        values,
        label,
        maximum_items=MAX_HANDOFF_EVIDENCE_ITEMS,
        maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
    )
    for index, kind in enumerate(values):
        if not EVIDENCE_KIND_PATTERN.fullmatch(kind):
            raise ContractError(
                f"{label}[{index}]: malformed: must be a lower_snake_case evidence kind"
            )
    if values != sorted(values):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return values


def _handoff_cross_file_scope(value: object, label: str) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ContractError(f"{label}: malformed: must be an array")
    if len(value) > MAX_HANDOFF_CROSS_FILE_ITEMS:
        raise ContractError(
            f"{label}: malformed: exceeds {MAX_HANDOFF_CROSS_FILE_ITEMS} item(s)"
        )
    result: list[dict[str, str]] = []
    total_bytes = 0
    for index, item in enumerate(value):
        raw = _exact_keys(
            item,
            f"{label}[{index}]",
            required={"path", "required_sentence"},
        )
        path = _handoff_path(raw["path"], f"{label}[{index}].path")
        sentence = _string(
            raw["required_sentence"],
            f"{label}[{index}].required_sentence",
            limit=MAX_HANDOFF_CROSS_FILE_TEXT_BYTES,
        )
        total_bytes += len(path.encode("utf-8")) + len(sentence.encode("utf-8"))
        if total_bytes > MAX_HANDOFF_SCOPE_BYTES:
            raise ContractError(
                f"{label}: malformed: exceeds {MAX_HANDOFF_SCOPE_BYTES} UTF-8 bytes"
            )
        result.append({"path": path, "required_sentence": sentence})
    identities = [(item["path"], item["required_sentence"]) for item in result]
    if len(set(identities)) != len(identities):
        raise ContractError(f"{label}: malformed: must not contain duplicates")
    if identities != sorted(identities):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return result


def _handoff_requirements(value: object, label: str) -> dict[str, object]:
    """Validate the handoff facts that the worker brief, not a caller, owns."""

    raw = _exact_keys(
        value,
        label,
        required={"cross_file_scope", "required_evidence", "declared_exclusions"},
    )
    requirements = {
        "cross_file_scope": _handoff_cross_file_scope(
            raw["cross_file_scope"], f"{label}.cross_file_scope"
        ),
        "required_evidence": _handoff_evidence_kinds(
            raw["required_evidence"], f"{label}.required_evidence"
        ),
        "declared_exclusions": _handoff_paths(
            raw["declared_exclusions"],
            f"{label}.declared_exclusions",
            minimum=1,
        ),
    }
    exclusions = requirements["declared_exclusions"]
    assert isinstance(exclusions, list)
    if ".review-lineage" not in exclusions:
        raise ContractError(
            f"{label}.declared_exclusions: malformed: must declare .review-lineage"
        )
    return requirements


def _record_required_policy(
    cards: Sequence[Mapping[str, object]],
) -> list[dict[str, str]]:
    """Derive the exact report evidence obligations from compiled card metadata."""

    records: list[dict[str, str]] = []
    keys: set[str] = set()
    for card in cards:
        card_id = card["id"]
        required = card["record_required"]
        assert isinstance(card_id, str)
        assert isinstance(required, list)
        for key in required:
            assert isinstance(key, str)
            if key in keys:
                raise ContractError(
                    "cards.record_required: malformed: report evidence keys must be "
                    "globally unique across selected cards"
                )
            keys.add(key)
            records.append({"card_id": card_id, "key": key})
    if len(records) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(
            "cards.record_required: malformed: exceeds "
            f"{MAX_RECORD_REQUIRED_ITEMS} item(s)"
        )
    return sorted(records, key=lambda item: (item["card_id"], item["key"]))


def _card_ownership_policy(
    cards: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    """Retain card-level scopes for diff-derived final-report attribution."""

    rows: list[dict[str, object]] = []
    for card in cards:
        card_id = card["id"]
        ownership = card["ownership"]
        assert isinstance(card_id, str)
        assert isinstance(ownership, list)
        rows.append({"card_id": card_id, "ownership": ownership})
    return sorted(rows, key=lambda item: str(item["card_id"]))


def derive_workstream_handoff_policy(worker_brief: object) -> dict[str, object]:
    """Derive every handoff expectation from one canonical worker brief.

    The dispatch payload is the launch-time authority for the guide, selected
    cards, ownership, base, cross-file requirements, evidence and exclusions.
    The handoff itself never supplies a parallel policy.
    """

    _request_within_budget(worker_brief, "worker brief")
    raw = _exact_keys(
        worker_brief,
        "worker brief",
        required={
            "schema",
            "guide",
            "attempt",
            "cards",
            "ownership",
            "exact_base",
            "quality_ladder",
            "ledger_prohibition",
            "relevant_evidence",
            "output_contract",
            "handoff_contract",
            "safeguards",
            "execution_branch",
        },
    )
    if raw["schema"] != WORKER_BRIEF_SCHEMA:
        raise ContractError(
            "worker brief.schema: malformed: unsupported worker brief schema"
        )
    guide = _handoff_guide(raw["guide"], "worker brief.guide")
    cards = _cards(raw["cards"])
    card_ids = sorted(str(card["id"]) for card in cards)
    attempt = _attempt(raw["attempt"])
    ownership = _handoff_paths(raw["ownership"], "worker brief.ownership", minimum=1)
    base_raw = _exact_keys(
        raw["exact_base"],
        "worker brief.exact_base",
        required={
            "git_commit",
            "ref_set",
            "ref_set_digest",
            "provenance",
            "verification",
        },
    )
    base = _handoff_base(
        {
            "git_commit": base_raw["git_commit"],
            "ref_set": base_raw["ref_set"],
        },
        "worker brief.exact_base",
    )
    if base_raw["ref_set_digest"] != base["ref_set_digest"]:
        raise ContractError(
            "worker brief.exact_base.ref_set_digest: malformed: does not match ref_set"
        )
    handoff_raw = _exact_keys(
        raw["handoff_contract"],
        "worker brief.handoff_contract",
        required={
            "schema",
            "cross_file_scope",
            "required_evidence",
            "declared_exclusions",
        },
        optional={"record_required"},
    )
    if handoff_raw["schema"] != WORKSTREAM_HANDOFF_SCHEMA:
        raise ContractError(
            "worker brief.handoff_contract.schema: malformed: unsupported handoff schema"
        )
    requirements = _handoff_requirements(
        {
            "cross_file_scope": handoff_raw["cross_file_scope"],
            "required_evidence": handoff_raw["required_evidence"],
            "declared_exclusions": handoff_raw["declared_exclusions"],
        },
        "worker brief.handoff_contract",
    )
    record_required = _record_required_policy(cards)
    if "record_required" in handoff_raw:
        declared_records = _record_required_entries(
            handoff_raw["record_required"],
            "worker brief.handoff_contract.record_required",
        )
        if declared_records != record_required:
            raise ContractError(
                "worker brief.handoff_contract.record_required: malformed: must exactly "
                "match the selected cards' record-required evidence keys"
            )
    return {
        "worker_brief_digest": sha256_digest(worker_brief),
        "guide": guide,
        "cards": card_ids,
        "attempt_id": attempt["attempt_id"],
        "base": base,
        "owned_scope": ownership,
        "card_ownership": _card_ownership_policy(cards),
        "record_required": record_required,
        **requirements,
    }


def _handoff_base_evidence(value: object) -> dict[str, str]:
    raw = _exact_keys(
        value,
        "handoff.base_evidence",
        required={"git_commit", "ref_set_digest", "status"},
    )
    commit = _string(raw["git_commit"], "handoff.base_evidence.git_commit")
    if not GIT_COMMIT_PATTERN.fullmatch(commit):
        raise ContractError(
            "handoff.base_evidence.git_commit: malformed: must be a Git commit hash"
        )
    return {
        "git_commit": commit,
        "ref_set_digest": _digest(
            raw["ref_set_digest"], "handoff.base_evidence.ref_set_digest"
        ),
        "status": _string(raw["status"], "handoff.base_evidence.status", limit=64),
    }


def _handoff_ownership_result(value: object) -> dict[str, object]:
    raw = _exact_keys(
        value,
        "handoff.ownership_result",
        required={"status", "collisions"},
    )
    status = _string(raw["status"], "handoff.ownership_result.status", limit=64)
    if status not in {"clean", "build_import_restoration"}:
        raise ContractError(
            "handoff.ownership_result.status: ownership_collision: only clean or "
            "build_import_restoration is allowed; retry with the existing ownership rule"
        )
    collisions_value = raw["collisions"]
    if not isinstance(collisions_value, list):
        raise ContractError(
            "handoff.ownership_result.collisions: malformed: must be an array"
        )
    if len(collisions_value) > MAX_HANDOFF_CROSS_FILE_ITEMS:
        raise ContractError(
            "handoff.ownership_result.collisions: malformed: exceeds "
            f"{MAX_HANDOFF_CROSS_FILE_ITEMS} item(s)"
        )
    collisions: list[dict[str, str]] = []
    for index, item in enumerate(collisions_value):
        collision = _exact_keys(
            item,
            f"handoff.ownership_result.collisions[{index}]",
            required={"path", "failure_kind", "failure", "edit"},
        )
        failure_kind = _string(
            collision["failure_kind"],
            f"handoff.ownership_result.collisions[{index}].failure_kind",
            limit=64,
        )
        if failure_kind not in {"build", "import"}:
            raise ContractError(
                "handoff.ownership_result.collisions["
                f"{index}].failure_kind: ownership_collision: must be build or import"
            )
        collisions.append(
            {
                "path": _handoff_path(
                    collision["path"],
                    f"handoff.ownership_result.collisions[{index}].path",
                ),
                "failure_kind": failure_kind,
                "failure": _string(
                    collision["failure"],
                    f"handoff.ownership_result.collisions[{index}].failure",
                    limit=MAX_HANDOFF_CROSS_FILE_TEXT_BYTES,
                ),
                "edit": _string(
                    collision["edit"],
                    f"handoff.ownership_result.collisions[{index}].edit",
                    limit=MAX_HANDOFF_CROSS_FILE_TEXT_BYTES,
                ),
            }
        )
    collision_paths = [item["path"] for item in collisions]
    if len(set(collision_paths)) != len(collision_paths):
        raise ContractError(
            "handoff.ownership_result.collisions: malformed: must not repeat paths"
        )
    if collision_paths != sorted(collision_paths):
        raise ContractError(
            "handoff.ownership_result.collisions: malformed: must be lexically sorted; "
            "retry without normalization"
        )
    if status == "clean" and collisions:
        raise ContractError(
            "handoff.ownership_result: ownership_collision: clean cannot report collisions"
        )
    if status == "build_import_restoration" and not collisions:
        raise ContractError(
            "handoff.ownership_result: ownership_collision: restoration requires a "
            "build or import failure record"
        )
    return {"status": status, "collisions": collisions}


def _handoff_required_evidence(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise ContractError(
            "handoff.required_evidence: malformed: must be a non-empty array"
        )
    if len(value) > MAX_HANDOFF_EVIDENCE_ITEMS:
        raise ContractError(
            "handoff.required_evidence: malformed: exceeds "
            f"{MAX_HANDOFF_EVIDENCE_ITEMS} item(s)"
        )
    result: list[dict[str, str]] = []
    total_bytes = 0
    for index, item in enumerate(value):
        raw = _exact_keys(
            item,
            f"handoff.required_evidence[{index}]",
            required={"card_id", "kind", "output"},
        )
        card_id = _string(
            raw["card_id"],
            f"handoff.required_evidence[{index}].card_id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(
                f"handoff.required_evidence[{index}].card_id: malformed: must be an IMPL card id"
            )
        kind = _string(
            raw["kind"], f"handoff.required_evidence[{index}].kind", limit=64
        )
        if not EVIDENCE_KIND_PATTERN.fullmatch(kind):
            raise ContractError(
                f"handoff.required_evidence[{index}].kind: malformed: must be lower_snake_case"
            )
        output = _string(
            raw["output"],
            f"handoff.required_evidence[{index}].output",
            limit=MAX_HANDOFF_EVIDENCE_OUTPUT_BYTES,
        )
        total_bytes += (
            len(card_id.encode("utf-8"))
            + len(kind.encode("utf-8"))
            + len(output.encode("utf-8"))
        )
        if total_bytes > MAX_HANDOFF_SCOPE_BYTES:
            raise ContractError(
                f"handoff.required_evidence: malformed: exceeds {MAX_HANDOFF_SCOPE_BYTES} UTF-8 bytes"
            )
        result.append({"card_id": card_id, "kind": kind, "output": output})
    identities = [(item["card_id"], item["kind"]) for item in result]
    if len(set(identities)) != len(identities):
        raise ContractError(
            "handoff.required_evidence: malformed: must not repeat card/evidence pairs"
        )
    if identities != sorted(identities):
        raise ContractError(
            "handoff.required_evidence: malformed: must be lexically sorted; retry without normalization"
        )
    return result


def _record_required_entries(value: object, label: str) -> list[dict[str, str]]:
    """Validate the immutable card/key obligation list carried by one brief."""

    if not isinstance(value, list):
        raise ContractError(f"{label}: malformed: must be an array")
    if len(value) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(
            f"{label}: malformed: exceeds {MAX_RECORD_REQUIRED_ITEMS} item(s)"
        )
    result: list[dict[str, str]] = []
    keys: set[str] = set()
    for index, item in enumerate(value):
        raw = _exact_keys(
            item,
            f"{label}[{index}]",
            required={"card_id", "key"},
        )
        card_id = _string(
            raw["card_id"],
            f"{label}[{index}].card_id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(
                f"{label}[{index}].card_id: malformed: must be an IMPL card id"
            )
        key = _record_evidence_key(raw["key"], f"{label}[{index}].key")
        if key in keys:
            raise ContractError(
                f"{label}: duplicate_record_key: {key} must identify exactly one report record"
            )
        keys.add(key)
        result.append({"card_id": card_id, "key": key})
    identities = [(item["card_id"], item["key"]) for item in result]
    if len(set(identities)) != len(identities):
        raise ContractError(
            f"{label}: duplicate_record_key: must not repeat card/key pairs"
        )
    if identities != sorted(identities):
        raise ContractError(
            f"{label}: malformed: must be lexically sorted; retry without normalization"
        )
    return result


def _handoff_record_evidence(value: object) -> list[dict[str, str]]:
    """Read exact fenced report records while preserving their bytes unchanged."""

    if not isinstance(value, list):
        raise ContractError("handoff.record_evidence: malformed: must be an array")
    if len(value) > MAX_RECORD_REQUIRED_ITEMS:
        raise ContractError(
            "handoff.record_evidence: malformed: exceeds "
            f"{MAX_RECORD_REQUIRED_ITEMS} item(s)"
        )
    result: list[dict[str, str]] = []
    keys: set[str] = set()
    for index, item in enumerate(value):
        raw = _exact_keys(
            item,
            f"handoff.record_evidence[{index}]",
            required={"card_id", "key", "fenced_output"},
        )
        card_id = _string(
            raw["card_id"],
            f"handoff.record_evidence[{index}].card_id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(
                "handoff.record_evidence["
                f"{index}].card_id: malformed: must be an IMPL card id"
            )
        key = _record_evidence_key(raw["key"], f"handoff.record_evidence[{index}].key")
        parsed = _parse_fenced_record_evidence(
            raw["fenced_output"], f"handoff.record_evidence[{index}].fenced_output"
        )
        if parsed["card_id"] != card_id or parsed["key"] != key:
            raise ContractError(
                "handoff.record_evidence["
                f"{index}]: wrong_card_record_key: marker must match the record card_id and key"
            )
        body = "\n".join(parsed["fenced_output"].split("\n")[2:-1])
        for prior in result:
            prior_body = "\n".join(prior["fenced_output"].split("\n")[2:-1])
            if prior["key"] != key and prior_body == body:
                raise ContractError(
                    "handoff.record_evidence["
                    f"{index}]: duplicate_record_output: byte-identical captured "
                    f"output under two record keys ({prior['key']}, {key}); each "
                    "record-required item needs its own captured output"
                )
        if key in keys:
            raise ContractError(
                "handoff.record_evidence: duplicate_record_key: "
                f"{key} must identify exactly one report record"
            )
        keys.add(key)
        result.append(
            {"card_id": card_id, "key": key, "fenced_output": parsed["fenced_output"]}
        )
    identities = [(item["card_id"], item["key"]) for item in result]
    if len(set(identities)) != len(identities):
        raise ContractError(
            "handoff.record_evidence: duplicate_record_key: must not repeat card/key pairs"
        )
    if identities != sorted(identities):
        raise ContractError(
            "handoff.record_evidence: malformed: must be lexically sorted; retry without normalization"
        )
    return result


def _workstream_handoff(value: object) -> dict[str, object]:
    raw = _exact_keys(
        value,
        "handoff",
        required={
            "schema",
            "worker_brief_digest",
            "guide",
            "cards",
            "base_evidence",
            "owned_scope",
            "cross_file_scope",
            "ownership_result",
            "required_evidence",
            "declared_exclusions",
        },
        optional={"record_evidence"},
    )
    schema = _string(raw["schema"], "handoff.schema")
    if schema != WORKSTREAM_HANDOFF_SCHEMA:
        raise ContractError("handoff.schema: malformed: unsupported handoff schema")
    return {
        "schema": schema,
        "worker_brief_digest": _digest(
            raw["worker_brief_digest"], "handoff.worker_brief_digest"
        ),
        "guide": _handoff_guide(raw["guide"], "handoff.guide"),
        "cards": _handoff_card_ids(raw["cards"], "handoff.cards"),
        "base_evidence": _handoff_base_evidence(raw["base_evidence"]),
        "owned_scope": _handoff_paths(
            raw["owned_scope"], "handoff.owned_scope", minimum=1
        ),
        "cross_file_scope": _handoff_cross_file_scope(
            raw["cross_file_scope"], "handoff.cross_file_scope"
        ),
        "ownership_result": _handoff_ownership_result(raw["ownership_result"]),
        "required_evidence": _handoff_required_evidence(raw["required_evidence"]),
        "record_evidence": _handoff_record_evidence(raw.get("record_evidence", [])),
        "declared_exclusions": _handoff_paths(
            raw["declared_exclusions"],
            "handoff.declared_exclusions",
            minimum=1,
        ),
    }


def validate_workstream_handoff(
    worker_brief: object,
    handoff: object,
    changed_files: object,
    *,
    protected_range_commit_count: int = 1,
) -> dict[str, object]:
    """Accept one exact worker handoff only before existing merge coordination.

    Policy is derived solely from the byte-bound brief.  ``BASE_OK`` and the
    Git-derived change list are external facts; this pure validator neither
    writes lineage nor changes Git state.
    """

    if (
        not isinstance(protected_range_commit_count, int)
        or isinstance(protected_range_commit_count, bool)
        or protected_range_commit_count < 1
    ):
        raise ContractError(
            "protected_range_commit_count: malformed: must be a positive integer"
        )
    _request_within_budget(
        {
            "worker_brief": worker_brief,
            "handoff": handoff,
            "changed_files": changed_files,
        },
        "workstream handoff request",
    )
    declared_policy = derive_workstream_handoff_policy(worker_brief)
    candidate = _workstream_handoff(handoff)
    committed_files = _raw_git_paths(
        changed_files,
        "changed_files",
        minimum=1,
    )
    if candidate["worker_brief_digest"] != declared_policy["worker_brief_digest"]:
        raise ContractError(
            "handoff.worker_brief_digest: brief_mismatch: must exactly bind the canonical "
            "worker brief used for this launch"
        )
    policy_guide = declared_policy["guide"]
    handoff_guide = candidate["guide"]
    assert isinstance(policy_guide, dict)
    assert isinstance(handoff_guide, dict)
    if handoff_guide != policy_guide:
        raise ContractError(
            "handoff.guide: out_of_scope: must exactly match the declared guide identity; "
            "retry from the selected guide"
        )
    policy_cards = declared_policy["cards"]
    selected_cards = candidate["cards"]
    assert isinstance(policy_cards, list)
    assert isinstance(selected_cards, list)
    if selected_cards != policy_cards:
        unknown = [card_id for card_id in selected_cards if card_id not in policy_cards]
        if unknown:
            raise ContractError(
                "handoff.cards: unknown_card: "
                f"{unknown[0]} is not declared by the canonical worker brief"
            )
        raise ContractError(
            "handoff.cards: out_of_scope: must exactly match cards in the canonical "
            "worker brief"
        )
    evidence = candidate["base_evidence"]
    base = declared_policy["base"]
    assert isinstance(evidence, dict)
    assert isinstance(base, dict)
    if evidence["status"] != "BASE_OK":
        raise ContractError(
            "handoff.base_evidence.status: stale_base: expected BASE_OK; re-run base "
            "verification before merge"
        )
    if evidence["git_commit"] != base["git_commit"]:
        raise ContractError(
            "handoff.base_evidence.git_commit: stale_base: does not match the declared "
            "base; re-run the workstream"
        )
    if evidence["ref_set_digest"] != base["ref_set_digest"]:
        raise ContractError(
            "handoff.base_evidence.ref_set_digest: stale_base: does not match the declared "
            "base ref set; re-run the workstream"
        )
    expected_owned_scope = declared_policy["owned_scope"]
    owned_scope = candidate["owned_scope"]
    assert isinstance(owned_scope, list)
    assert isinstance(expected_owned_scope, list)
    if owned_scope != expected_owned_scope:
        raise ContractError(
            "handoff.owned_scope: out_of_scope: must exactly match canonical worker-brief "
            "ownership; retry without widening or dropping scope"
        )
    expected_cross_file_scope = declared_policy["cross_file_scope"]
    cross_file_scope = candidate["cross_file_scope"]
    assert isinstance(cross_file_scope, list)
    assert isinstance(expected_cross_file_scope, list)
    missing_cross_file = [
        item for item in expected_cross_file_scope if item not in cross_file_scope
    ]
    if missing_cross_file:
        missing_path = missing_cross_file[0]["path"]
        raise ContractError(
            "handoff.cross_file_scope: missing_cross_file: "
            f"{missing_path} must carry the declared exact sentence; retry the handoff"
        )
    if cross_file_scope != expected_cross_file_scope:
        raise ContractError(
            "handoff.cross_file_scope: out_of_scope: contains a file or sentence not "
            "declared by selected cards"
        )
    exclusions = declared_policy["declared_exclusions"]
    handoff_exclusions = candidate["declared_exclusions"]
    assert isinstance(exclusions, list)
    assert isinstance(handoff_exclusions, list)
    if handoff_exclusions != exclusions:
        raise ContractError(
            "handoff.declared_exclusions: out_of_scope: must exactly match policy exclusions"
        )
    required_evidence_kinds = declared_policy["required_evidence"]
    assert isinstance(required_evidence_kinds, list)
    expected_evidence = sorted(
        (card_id, kind) for card_id in policy_cards for kind in required_evidence_kinds
    )
    handoff_evidence = candidate["required_evidence"]
    assert isinstance(handoff_evidence, list)
    actual_evidence = [(item["card_id"], item["kind"]) for item in handoff_evidence]
    for index, (card_id, _kind) in enumerate(actual_evidence):
        if card_id not in selected_cards:
            raise ContractError(
                f"handoff.required_evidence[{index}].card_id: unknown_card: {card_id} "
                "is not selected for this handoff"
            )
    missing_evidence = [
        item for item in expected_evidence if item not in actual_evidence
    ]
    if missing_evidence:
        card_id, kind = missing_evidence[0]
        raise ContractError(
            "handoff.required_evidence: missing_evidence: "
            f"{card_id}/{kind} needs actual output; retry after its targeted check"
        )
    if actual_evidence != expected_evidence:
        raise ContractError(
            "handoff.required_evidence: out_of_scope: contains evidence not required by "
            "selected cards"
        )
    expected_records = declared_policy["record_required"]
    handoff_records = candidate["record_evidence"]
    assert isinstance(expected_records, list)
    assert isinstance(handoff_records, list)
    actual_records = [(item["card_id"], item["key"]) for item in handoff_records]
    for index, (card_id, _key) in enumerate(actual_records):
        if card_id not in selected_cards:
            raise ContractError(
                f"handoff.record_evidence[{index}].card_id: unknown_card: {card_id} "
                "is not selected for this handoff"
            )
    expected_record_pairs = [
        (item["card_id"], item["key"]) for item in expected_records
    ]
    missing_records = [
        pair for pair in expected_record_pairs if pair not in actual_records
    ]
    if missing_records:
        card_id, key = missing_records[0]
        raise ContractError(
            "handoff.record_evidence: missing_record_evidence: "
            f"{card_id}/{key} needs non-empty fenced output; retry after recording it"
        )
    if actual_records != expected_record_pairs:
        raise ContractError(
            "handoff.record_evidence: orphan_record_evidence: contains a record key "
            "not required by the canonical worker brief"
        )
    ownership_result = candidate["ownership_result"]
    assert isinstance(ownership_result, dict)
    collisions = ownership_result["collisions"]
    assert isinstance(collisions, list)
    collision_paths = {item["path"] for item in collisions}
    for collision in collisions:
        path = collision["path"]
        assert isinstance(path, str)
        if any(_path_is_within(path, scope) for scope in expected_owned_scope):
            raise ContractError(
                "handoff.ownership_result.collisions: ownership_collision: "
                f"{path} is already owned by this handoff"
            )
        if path not in committed_files:
            raise ContractError(
                "handoff.ownership_result.collisions: ownership_collision: "
                f"{path} is not in the committed file list"
            )
    cross_file_paths = {item["path"] for item in expected_cross_file_scope}
    # The most specific refusal reports first: excluded_file and out_of_scope
    # classify each path before the serial diagnosis, so a worker that wrote
    # into an excluded or deferred path is told the real violation.  Only the
    # residual foreign path gets the serial diagnosis, and only on a
    # multi-commit protected range; a single-commit range keeps the ordinary
    # ownership refusal.
    for index, path in enumerate(committed_files):
        if any(_path_is_within(path, exclusion) for exclusion in exclusions):
            raise ContractError(
                f"changed_files[{index}]: excluded_file: {path} is declared excluded"
            )
        if any(_path_is_within(path, scope) for scope in expected_owned_scope):
            continue
        if path in collision_paths:
            continue
        if path in cross_file_paths:
            raise ContractError(
                "changed_files["
                f"{index}]: out_of_scope: {path} is deferred cross-file work, not a worker edit"
            )
        if protected_range_commit_count > 1:
            raise ContractError(
                "repository.diff: serial_base_contamination: protected commit spans "
                f"{protected_range_commit_count} commits from the canonical "
                "worker-brief base and its base-to-result diff contains "
                f"{path} outside canonical worker ownership; re-run the worker on an "
                "isolated ref from the exact canonical worker-brief base. Do not "
                "reclassify foreign paths as unclaimed_files."
            )
        raise ContractError(
            "changed_files["
            f"{index}]: ownership_collision: {path} is outside canonical worker-brief "
            "ownership; record only a minimal build/import restoration"
        )
    attempt_id = declared_policy["attempt_id"]
    card_ownership = declared_policy["card_ownership"]
    assert isinstance(attempt_id, str)
    assert isinstance(card_ownership, list)
    attribution = derive_attempt_file_attribution(
        attempt_id,
        committed_files,
        card_ownership,
        owned_scope=expected_owned_scope,
        approved_restoration_files=sorted(collision_paths),
    )
    return {
        "schema": WORKSTREAM_HANDOFF_SCHEMA,
        "status": "accepted",
        "worker_brief_digest": candidate["worker_brief_digest"],
        "guide": handoff_guide,
        "cards": selected_cards,
        "base_evidence": evidence,
        "changed_files": committed_files,
        "record_evidence": handoff_records,
        "file_attribution": attribution,
        "authority_boundary": (
            "canonical worker brief determines policy; BASE_OK and committed-file facts "
            "are externally checked, and this validator does not write lineage or merge"
        ),
    }


def _attribution_card_ownership(value: object) -> list[dict[str, object]]:
    """Read the card scopes used only to reconcile an actual Git diff."""

    if not isinstance(value, list) or not value:
        raise ContractError(
            "card_ownership: malformed: must be a non-empty array of selected cards"
        )
    if len(value) > MAX_WORKER_CARD_ITEMS:
        raise ContractError(
            f"card_ownership: malformed: exceeds {MAX_WORKER_CARD_ITEMS} item(s)"
        )
    rows: list[dict[str, object]] = []
    for index, item in enumerate(value):
        raw = _exact_keys(
            item,
            f"card_ownership[{index}]",
            required={"card_id", "ownership"},
        )
        card_id = _string(
            raw["card_id"],
            f"card_ownership[{index}].card_id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not CARD_ID_PATTERN.fullmatch(card_id):
            raise ContractError(
                f"card_ownership[{index}].card_id: malformed: must be an IMPL card id"
            )
        rows.append(
            {
                "card_id": card_id,
                "ownership": _handoff_paths(
                    raw["ownership"], f"card_ownership[{index}].ownership"
                ),
            }
        )
    card_ids = [str(item["card_id"]) for item in rows]
    if len(set(card_ids)) != len(card_ids):
        raise ContractError("card_ownership: malformed: must not repeat card ids")
    if card_ids != sorted(card_ids):
        raise ContractError(
            "card_ownership: malformed: must be lexically sorted; retry without normalization"
        )
    return rows


def derive_attempt_file_attribution(
    attempt_id: object,
    changed_files: object,
    card_ownership: object,
    *,
    owned_scope: object,
    approved_restoration_files: object,
) -> dict[str, object]:
    """Reconcile one committed attempt diff with its card-level ownership rows.

    ``changed_files`` is intentionally a pre-derived, raw Git ``--name-only -z``
    list.  ``workstream_handoff.py`` is the repository-bound reader that obtains
    it from a protected commit; this pure function never accepts a claimed file
    list from a report author as a substitute for that Git result.  The caller
    also supplies the canonical workstream scope and only already-validated
    build/import restoration paths, so the matrix cannot relabel a foreign
    source edit as ``unclaimed_files``.
    """

    identifier = _string(attempt_id, "attempt_id", limit=MAX_ATTEMPT_IDENTIFIER_BYTES)
    files = _raw_git_paths(changed_files, "changed_files")
    cards = _attribution_card_ownership(card_ownership)
    scope = _handoff_paths(owned_scope, "owned_scope", minimum=1)
    restoration_files = _raw_git_paths(
        approved_restoration_files,
        "approved_restoration_files",
    )
    report_files = [
        path for path in files if not _path_is_within(path, ".review-lineage")
    ]
    bookkeeping_files = [
        path for path in files if _path_is_within(path, ".review-lineage")
    ]
    for path in restoration_files:
        if path not in report_files:
            raise ContractError(
                "approved_restoration_files: ownership_collision: must name a "
                "non-bookkeeping path in the committed file list"
            )
        if any(_path_is_within(path, item) for item in scope):
            raise ContractError(
                "approved_restoration_files: ownership_collision: must remain "
                "outside canonical workstream ownership"
            )
    restoration_set = set(restoration_files)
    owned_report_files = [path for path in report_files if path not in restoration_set]
    for path in owned_report_files:
        if not any(_path_is_within(path, item) for item in scope):
            raise ContractError(
                "changed_files: ownership_collision: a non-restoration path is "
                "outside canonical workstream ownership"
            )
    ownership_rows: list[tuple[str, list[str]]] = []
    for card in cards:
        card_id = card["card_id"]
        ownership = card["ownership"]
        assert isinstance(card_id, str)
        assert isinstance(ownership, list)
        ownership_rows.append((card_id, ownership))

    rows: list[dict[str, object]] = []
    shared_files: list[dict[str, object]] = []
    unclaimed_files: list[str] = []
    claimed_files: list[str] = []
    for path in owned_report_files:
        owners = [
            card_id
            for card_id, ownership in ownership_rows
            if any(_path_is_within(path, scope) for scope in ownership)
        ]
        if not owners:
            unclaimed_files.append(path)
        else:
            claimed_files.append(path)
        if len(owners) > 1:
            shared_files.append({"path": path, "card_ids": owners})
    for card_id, ownership in ownership_rows:
        rows.append(
            {
                "card_id": card_id,
                "files": [
                    path
                    for path in owned_report_files
                    if any(_path_is_within(path, scope) for scope in ownership)
                ],
            }
        )
    return {
        "schema": ATTEMPT_FILE_ATTRIBUTION_SCHEMA,
        "attempt_id": identifier,
        "changed_files": files,
        "excluded_graph_bookkeeping_files": bookkeeping_files,
        "card_rows": rows,
        "shared_files": shared_files,
        "unclaimed_files": unclaimed_files,
        "approved_restoration_files": restoration_files,
        "reconciliation": {
            "status": "complete",
            "report_files": report_files,
            "claimed_files": claimed_files,
            "unclaimed_files": unclaimed_files,
            "approved_restoration_files": restoration_files,
        },
    }


def _environment(value: object, label: str) -> dict[str, str]:
    mapping = _mapping(value, label)
    if len(mapping) > MAX_ENVIRONMENT_ITEMS:
        raise ContractError(f"{label} exceeds {MAX_ENVIRONMENT_ITEMS} item(s)")
    result: dict[str, str] = {}
    for key, raw in mapping.items():
        normalized_key = _string(key, f"{label} key", limit=MAX_ENVIRONMENT_KEY_BYTES)
        if normalized_key in result:
            raise ContractError(f"{label} repeats normalized key {normalized_key}")
        result[normalized_key] = _string(
            raw, f"{label}.{key}", limit=MAX_ENVIRONMENT_VALUE_BYTES
        )
    _bounded_items(
        [f"{key}={item}" for key, item in result.items()],
        label,
        maximum_items=MAX_ENVIRONMENT_ITEMS,
        maximum_bytes=MAX_ENVIRONMENT_BYTES,
    )
    return dict(sorted(result.items()))


def compile_quality_receipt(request: object) -> dict[str, object]:
    """Compile the complete exact-match identity for one quality gate."""

    _request_within_budget(request, "quality receipt request")
    raw = _exact_keys(
        request,
        "quality receipt request",
        required={
            "snapshot_ref_set",
            "argv",
            "toolchain",
            "environment",
            "exit_state",
            "log_digest",
            "duration_ms",
            "changed_surface",
            "cross_cutting_reason",
        },
    )
    ref_set = canonical_ref_set(raw["snapshot_ref_set"])
    argv = _bounded_items(
        _strings(raw["argv"], "argv", minimum=1, limit=MAX_QUALITY_ARGV_TOKEN_BYTES),
        "argv",
        maximum_items=MAX_QUALITY_ARGV_ITEMS,
        maximum_bytes=MAX_QUALITY_ARGV_BYTES,
    )
    if any("\n" in item or "\r" in item for item in argv):
        raise ContractError("argv tokens must not contain line breaks")
    toolchain = _environment(raw["toolchain"], "toolchain")
    environment = _environment(raw["environment"], "environment")
    exit_state = _string(raw["exit_state"], "exit_state")
    if exit_state not in {"passed", "failed", "blocked"}:
        raise ContractError("exit_state must be passed, failed, or blocked")
    duration_ms = raw["duration_ms"]
    if (
        not isinstance(duration_ms, int)
        or isinstance(duration_ms, bool)
        or duration_ms < 0
        or duration_ms > MAX_DURATION_MS
    ):
        raise ContractError(
            f"duration_ms must be a non-negative integer no greater than {MAX_DURATION_MS}"
        )
    changed_input = _bounded_items(
        _strings(
            raw["changed_surface"],
            "changed_surface",
            limit=MAX_CHANGED_SURFACE_PATH_BYTES,
        ),
        "changed_surface",
        maximum_items=MAX_CHANGED_SURFACE_ITEMS,
        maximum_bytes=MAX_CHANGED_SURFACE_BYTES,
    )
    changed_surface = sorted(
        _path(item, f"changed_surface[{index}]")
        for index, item in enumerate(changed_input)
    )
    if len(set(changed_surface)) != len(changed_surface):
        raise ContractError("changed_surface must not contain duplicates")
    reason = raw["cross_cutting_reason"]
    if reason is not None:
        reason = _string(
            reason, "cross_cutting_reason", limit=MAX_CROSS_CUTTING_REASON_BYTES
        )
    identity: dict[str, object] = {
        "snapshot_ref_set": ref_set,
        "snapshot_ref_set_digest": sha256_digest(ref_set),
        "argv": argv,
        "argv_digest": sha256_digest(argv),
        "toolchain": toolchain,
        "environment": environment,
        "toolchain_environment_digest": sha256_digest(
            {"toolchain": toolchain, "environment": environment}
        ),
        "exit_state": exit_state,
        "log_digest": _digest(raw["log_digest"], "log_digest"),
        "duration_ms": duration_ms,
        "changed_surface": changed_surface,
        "cross_cutting_reason": reason,
    }
    return {
        "schema": QUALITY_RECEIPT_SCHEMA,
        "identity": identity,
        "identity_digest": sha256_digest(identity),
    }


def validate_quality_receipt(receipt: object) -> dict[str, object]:
    """Rebuild a receipt so hand-edited identities cannot be reused."""

    raw = _exact_keys(
        receipt,
        "quality receipt",
        required={"schema", "identity", "identity_digest"},
    )
    if raw["schema"] != QUALITY_RECEIPT_SCHEMA:
        raise ContractError("quality receipt has an unsupported schema")
    identity = _mapping(raw["identity"], "quality receipt identity")
    rebuilt = compile_quality_receipt(
        {
            "snapshot_ref_set": identity.get("snapshot_ref_set"),
            "argv": identity.get("argv"),
            "toolchain": identity.get("toolchain"),
            "environment": identity.get("environment"),
            "exit_state": identity.get("exit_state"),
            "log_digest": identity.get("log_digest"),
            "duration_ms": identity.get("duration_ms"),
            "changed_surface": identity.get("changed_surface"),
            "cross_cutting_reason": identity.get("cross_cutting_reason"),
        }
    )
    if raw["identity"] != rebuilt["identity"]:
        raise ContractError("quality receipt identity is not canonical")
    if raw["identity_digest"] != rebuilt["identity_digest"]:
        raise ContractError("quality receipt identity_digest does not match identity")
    return rebuilt


QUALITY_IDENTITY_FIELDS = (
    "snapshot_ref_set",
    "argv",
    "toolchain",
    "environment",
    "exit_state",
    "log_digest",
    "duration_ms",
    "changed_surface",
    "cross_cutting_reason",
)


def compare_quality_receipts(expected: object, candidate: object) -> dict[str, object]:
    """Return the fail-closed decision for exact receipt reuse."""

    left = validate_quality_receipt(expected)
    right = validate_quality_receipt(candidate)
    left_identity = _mapping(left["identity"], "expected receipt identity")
    right_identity = _mapping(right["identity"], "candidate receipt identity")
    mismatches = [
        field
        for field in QUALITY_IDENTITY_FIELDS
        if left_identity[field] != right_identity[field]
    ]
    return {
        "reuse": "accepted" if not mismatches else "refused",
        "mismatches": mismatches,
        "expected_identity_digest": left["identity_digest"],
        "candidate_identity_digest": right["identity_digest"],
    }


@dataclass(frozen=True)
class PreparedExternalOutput:
    """A freshly checked external output destination with stable parent identity."""

    path: Path
    parent: Path
    basename: str
    parent_device: int
    parent_inode: int


def _open_directory_without_symlinks(path: Path) -> int:
    """Open an existing absolute directory one no-follow component at a time."""

    if (
        not hasattr(os, "O_DIRECTORY")
        or not hasattr(os, "O_NOFOLLOW")
        or os.open not in os.supports_dir_fd
    ):
        raise ContractError(
            "safe external output requires directory file-descriptor support"
        )
    if not path.is_absolute():
        raise ContractError("output parent must be an absolute directory")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        descriptor = os.open("/", flags)
    except OSError as error:
        raise ContractError("could not open the filesystem root safely") from error
    try:
        for component in path.parts[1:]:
            child = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
    except OSError as error:
        os.close(descriptor)
        raise ContractError(
            f"output parent must be an existing directory without symlinks: {path}"
        ) from error
    return descriptor


def prepare_external_output(root: Path, output: Path) -> PreparedExternalOutput:
    """Bind a new output file to an existing external parent without a path race."""

    if not output.is_absolute():
        raise ContractError("output must be an absolute path outside the repository")
    if output.name in {"", ".", ".."}:
        raise ContractError("output must name a file")
    try:
        resolved_root = root.resolve(strict=True)
        parent = output.parent.resolve(strict=True)
    except FileNotFoundError as error:
        raise ContractError("output parent must already exist") from error
    if not resolved_root.is_dir():
        raise ContractError("repository root must be an existing directory")
    path = parent / output.name
    if path.is_relative_to(resolved_root):
        raise ContractError("output must be outside the repository")
    descriptor = _open_directory_without_symlinks(parent)
    try:
        identity = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    return PreparedExternalOutput(
        path=path,
        parent=parent,
        basename=output.name,
        parent_device=identity.st_dev,
        parent_inode=identity.st_ino,
    )


@dataclass(frozen=True)
class Workstream:
    """A planning-only workstream with exclusive ownership."""

    identifier: str
    cards: tuple[str, ...]
    ownership: tuple[str, ...]
    depends_on: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "id": self.identifier,
            "cards": list(self.cards),
            "ownership": list(self.ownership),
            "depends_on": list(self.depends_on),
        }


def _workstreams(value: object) -> list[Workstream]:
    if not isinstance(value, list) or not value:
        raise ContractError("workstreams must be a non-empty array")
    if len(value) > MAX_MANIFEST_WORKSTREAMS:
        raise ContractError(f"workstreams exceeds {MAX_MANIFEST_WORKSTREAMS} item(s)")
    result: list[Workstream] = []
    ids: set[str] = set()
    cards_seen: set[str] = set()
    owners: dict[str, str] = {}
    ownership_bytes = 0
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"workstreams[{index}]",
            required={"id", "cards", "ownership", "depends_on"},
        )
        identifier = _string(
            item["id"],
            f"workstreams[{index}].id",
            limit=MAX_MANIFEST_IDENTIFIER_BYTES,
        )
        if not WORKSTREAM_ID_PATTERN.fullmatch(identifier):
            raise ContractError(
                f"workstreams[{index}].id must be an uppercase letter followed by "
                "letters, digits, _ or -"
            )
        if identifier in ids:
            raise ContractError(f"workstreams repeats id {identifier}")
        ids.add(identifier)
        cards = tuple(
            _bounded_items(
                _strings(
                    item["cards"],
                    f"workstreams[{index}].cards",
                    minimum=1,
                    limit=MAX_MANIFEST_IDENTIFIER_BYTES,
                ),
                f"workstreams[{index}].cards",
                maximum_items=MAX_MANIFEST_CARD_IDS_PER_WORKSTREAM,
                maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
            )
        )
        for card in cards:
            if not CARD_ID_PATTERN.fullmatch(card):
                raise ContractError(
                    f"workstreams[{index}].cards contains invalid card {card}"
                )
            if card in cards_seen:
                raise ContractError(f"card {card} belongs to more than one workstream")
            cards_seen.add(card)
            if len(cards_seen) > MAX_MANIFEST_CARD_IDS:
                raise ContractError(
                    f"workstreams cards exceed {MAX_MANIFEST_CARD_IDS} item(s)"
                )
        ownership = tuple(
            sorted(
                _path(path, f"workstreams[{index}].ownership")
                for path in _bounded_items(
                    _strings(
                        item["ownership"],
                        f"workstreams[{index}].ownership",
                        minimum=1,
                        limit=MAX_MANIFEST_OWNERSHIP_PATH_BYTES,
                    ),
                    f"workstreams[{index}].ownership",
                    maximum_items=MAX_MANIFEST_OWNERSHIP_ITEMS,
                    maximum_bytes=MAX_MANIFEST_OWNERSHIP_BYTES,
                )
            )
        )
        if len(set(ownership)) != len(ownership):
            raise ContractError(
                f"workstreams[{index}].ownership must not contain duplicates"
            )
        for path in ownership:
            ownership_bytes += len(path.encode("utf-8"))
            if len(owners) >= MAX_MANIFEST_OWNERSHIP_ITEMS:
                raise ContractError(
                    f"workstreams ownership exceeds {MAX_MANIFEST_OWNERSHIP_ITEMS} item(s)"
                )
            if ownership_bytes > MAX_MANIFEST_OWNERSHIP_BYTES:
                raise ContractError(
                    f"workstreams ownership exceeds {MAX_MANIFEST_OWNERSHIP_BYTES} UTF-8 bytes"
                )
            collisions = sorted(
                (existing, prior)
                for existing, prior in owners.items()
                if path == existing
                or path.startswith(f"{existing}/")
                or existing.startswith(f"{path}/")
            )
            if collisions:
                existing, prior = collisions[0]
                raise ContractError(
                    "ownership collision for "
                    f"{path} and {existing}: {prior} and {identifier}"
                )
            owners[path] = identifier
        depends_on = tuple(
            sorted(
                _bounded_items(
                    _strings(
                        item["depends_on"],
                        f"workstreams[{index}].depends_on",
                        limit=MAX_MANIFEST_IDENTIFIER_BYTES,
                    ),
                    f"workstreams[{index}].depends_on",
                    maximum_items=MAX_MANIFEST_DEPENDENCIES,
                    maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
                )
            )
        )
        if identifier in depends_on:
            raise ContractError(f"workstream {identifier} cannot depend on itself")
        result.append(Workstream(identifier, cards, ownership, depends_on))
    known = {item.identifier for item in result}
    unknown = sorted(
        dependency
        for item in result
        for dependency in item.depends_on
        if dependency not in known
    )
    if unknown:
        raise ContractError(
            f"workstreams depend on unknown id(s): {', '.join(unknown)}"
        )
    return sorted(result, key=lambda item: item.identifier)


def _layers(workstreams: Sequence[Workstream]) -> list[list[str]]:
    dependencies = {item.identifier: set(item.depends_on) for item in workstreams}
    remaining = set(dependencies)
    result: list[list[str]] = []
    while remaining:
        ready = sorted(
            identifier
            for identifier in remaining
            if not (dependencies[identifier] & remaining)
        )
        if not ready:
            raise ContractError("workstream DAG contains a cycle")
        result.append(ready)
        remaining.difference_update(ready)
    return result


def compile_round_manifest(
    request: object,
    *,
    guide_bytes: bytes | None = None,
) -> dict[str, object]:
    """Compile a planned DAG without dispatching, queueing, or writing lineage.

    A source-bound guide is parsed only from immutable bytes supplied by the
    thin resolver.  The pure contract never opens a working-tree guide path.
    """

    _request_within_budget(request, "round manifest request")
    raw = _exact_keys(
        request,
        "round manifest request",
        required={
            "guide_digest",
            "base_ref_set",
            "workstreams",
            "planned_ready_layer",
            "expected_launch_count",
        },
        optional={"completed_workstreams", "guide", "record_required", "legacy_v1"},
    )
    if "guide" not in raw and raw.get("legacy_v1") is not True:
        raise ContractError(
            "round manifest request: guide_binding_required: declare the "
            "source-bound guide identity, or state legacy_v1: true explicitly — "
            "an omitted guide must never silently erase record obligations"
        )
    guide_digest = _digest(raw["guide_digest"], "guide_digest")
    guide: dict[str, str] | None = None
    record_required: list[dict[str, object]] = []
    if "guide" in raw:
        guide = _source_bound_guide(raw["guide"], "guide")
        if guide["digest"] != guide_digest:
            raise ContractError(
                "guide.digest must exactly match guide_digest in the round manifest request"
            )
        if guide_bytes is None:
            raise ContractError(
                "source-bound guide compilation requires immutable guide bytes"
            )
        actual_guide_digest = f"sha256:{hashlib.sha256(guide_bytes).hexdigest()}"
        if actual_guide_digest != guide_digest:
            raise ContractError(
                "source-bound guide bytes do not match the declared guide digest"
            )
        if "record_required" not in raw:
            raise ContractError(
                "source-bound guide compilation requires an explicit record_required array"
            )
        assert guide_bytes is not None
    workstreams = _workstreams(raw["workstreams"])
    if guide is not None:
        assert guide_bytes is not None
        selected_cards = [
            card for workstream in workstreams for card in workstream.cards
        ]
        record_required = reconcile_guide_record_required(
            parse_guide_record_required(guide_bytes, selected_cards),
            raw["record_required"],
            selected_cards=selected_cards,
        )
    elif "record_required" in raw:
        raise ContractError("record_required declarations require a source-bound guide")
    _layers(workstreams)
    completed = sorted(
        _bounded_items(
            _strings(
                raw.get("completed_workstreams", []),
                "completed_workstreams",
                limit=MAX_MANIFEST_IDENTIFIER_BYTES,
            ),
            "completed_workstreams",
            maximum_items=MAX_MANIFEST_WORKSTREAMS,
            maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
        )
    )
    planned_ready = sorted(
        _bounded_items(
            _strings(
                raw["planned_ready_layer"],
                "planned_ready_layer",
                limit=MAX_MANIFEST_IDENTIFIER_BYTES,
            ),
            "planned_ready_layer",
            maximum_items=MAX_MANIFEST_WORKSTREAMS,
            maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
        )
    )
    known = {item.identifier for item in workstreams}
    unknown_completed = sorted(set(completed) - known)
    if unknown_completed:
        raise ContractError(
            "completed_workstreams names unknown workstream(s): "
            f"{', '.join(unknown_completed)}"
        )
    if len(set(completed)) != len(completed):
        raise ContractError("completed_workstreams must not contain duplicates")
    completed_set = set(completed)
    incomplete_dependencies = sorted(
        f"{item.identifier}->{dependency}"
        for item in workstreams
        if item.identifier in completed_set
        for dependency in item.depends_on
        if dependency not in completed_set
    )
    if incomplete_dependencies:
        raise ContractError(
            "completed_workstreams is not dependency-closed: "
            f"{', '.join(incomplete_dependencies)}"
        )
    unknown = sorted(set(planned_ready) - known)
    if unknown:
        raise ContractError(
            f"planned_ready_layer names unknown workstream(s): {', '.join(unknown)}"
        )
    planned_count = raw["expected_launch_count"]
    if (
        not isinstance(planned_count, int)
        or isinstance(planned_count, bool)
        or planned_count < 0
        or planned_count > len(workstreams)
    ):
        raise ContractError(
            "expected_launch_count must be a non-negative integer no greater than "
            "the number of workstreams"
        )
    remaining = [item for item in workstreams if item.identifier not in completed_set]
    derived_ready = [
        item.identifier
        for item in remaining
        if set(item.depends_on).issubset(completed_set)
    ]
    deviations: list[dict[str, object]] = []
    if planned_ready != derived_ready:
        deviations.append(
            {
                "kind": "planned_ready_layer_serialised",
                "planned": planned_ready,
                "compiler_derived": derived_ready,
            }
        )
    if planned_count != len(derived_ready):
        deviations.append(
            {
                "kind": "expected_launch_count_differs_from_compiler_readiness",
                "planned": planned_count,
                "compiler_derived": len(derived_ready),
            }
        )
    base_ref_set = canonical_ref_set(raw["base_ref_set"], "base_ref_set")
    result: dict[str, object] = {
        "schema": ROUND_MANIFEST_SCHEMA,
        "guide_digest": guide_digest,
        "base_ref_set": base_ref_set,
        "base_ref_set_digest": sha256_digest(base_ref_set),
        "completed_workstreams": completed,
        "authority_boundary": {
            "base_ref_set": (
                "caller_asserted; compiler validates structure but does not create "
                "or inspect a snapshot"
            ),
            "completed_workstreams": (
                "caller_asserted; compiler does not read lineage or prove integration"
            ),
            "ready_layer": (
                "compiler-derived solely from the supplied DAG and completed set; "
                "not a lineage, dispatch, queue, wait, start, or completion fact"
            ),
        },
        "workstreams": [item.as_dict() for item in workstreams],
        "dag": [
            {"workstream": item.identifier, "depends_on": list(item.depends_on)}
            for item in workstreams
        ],
        "ready_layer": derived_ready,
        "remaining_workstreams": [item.identifier for item in remaining],
        "expected_launch_count": len(derived_ready),
        "planned": {
            "ready_layer": planned_ready,
            "expected_launch_count": planned_count,
        },
        "plan_vs_derived": {
            "status": "match" if not deviations else "deviation",
            "deviations": deviations,
            "observation_scope": "compiler-planning-only",
        },
    }
    if guide is not None:
        # Keep v1 manifests without a source-bound guide byte-for-byte
        # compatible. A bound guide, including one with zero markers, always
        # carries an explicit derived set.
        result["guide"] = guide
        result["record_required"] = record_required
    return result


def validate_compiled_round_manifest(
    value: object,
    *,
    guide_bytes: bytes | None = None,
) -> dict[str, object]:
    """Rebuild and exactly match a manifest emitted by :func:`compile_round_manifest`.

    The ready-layer runner consumes an externally stored compiled manifest.  It
    must not trust a hand-edited copy of that output, so this validator rebuilds
    the only accepted compiler request from the canonical fields and compares
    every emitted field.  This is deliberately planning-only: it neither reads
    lineage nor claims that any workstream was dispatched or completed.
    """

    _request_within_budget(value, "compiled round manifest")
    raw = _exact_keys(
        value,
        "compiled round manifest",
        required={
            "schema",
            "guide_digest",
            "base_ref_set",
            "base_ref_set_digest",
            "completed_workstreams",
            "authority_boundary",
            "workstreams",
            "dag",
            "ready_layer",
            "remaining_workstreams",
            "expected_launch_count",
            "planned",
            "plan_vs_derived",
        },
        optional={"guide", "record_required"},
    )
    planned = _exact_keys(
        raw["planned"],
        "compiled round manifest.planned",
        required={"ready_layer", "expected_launch_count"},
    )
    request: dict[str, object] = {
        "guide_digest": raw["guide_digest"],
        "base_ref_set": raw["base_ref_set"],
        "workstreams": raw["workstreams"],
        "completed_workstreams": raw["completed_workstreams"],
        "planned_ready_layer": planned["ready_layer"],
        "expected_launch_count": planned["expected_launch_count"],
    }
    if "guide" in raw:
        if "record_required" not in raw:
            raise ContractError(
                "source-bound compiled round manifest requires record_required"
            )
        request["guide"] = raw["guide"]
        request["record_required"] = raw["record_required"]
    elif "record_required" in raw:
        raise ContractError(
            "non-source-bound compiled round manifest must not carry record_required"
        )
    else:
        # A compiled manifest without a guide binding already consumed its
        # explicit legacy_v1 opt-out at compile time; the reconstruction
        # restates it so revalidation cannot refuse what compilation accepted.
        request["legacy_v1"] = True
    expected = compile_round_manifest(request, guide_bytes=guide_bytes)
    if canonical_json(raw) != canonical_json(expected):
        raise ContractError(
            "compiled round manifest does not exactly reproduce compiler output"
        )
    plan_vs_derived = expected["plan_vs_derived"]
    assert isinstance(plan_vs_derived, Mapping)
    if plan_vs_derived["status"] != "match":
        raise ContractError("compiled round manifest has a plan_vs_derived deviation")
    return expected


def _local_ready_argv(value: object, label: str) -> list[str]:
    """Validate one direct argv vector without accepting a shell program."""

    if not isinstance(value, list):
        raise ContractError(f"{label} must be a non-empty argv array, not shell text")
    if not value:
        raise ContractError(f"{label} must contain at least one argv item")
    if len(value) > MAX_LOCAL_READY_ARGV_ITEMS:
        raise ContractError(f"{label} exceeds {MAX_LOCAL_READY_ARGV_ITEMS} item(s)")
    argv = [
        _string(item, f"{label}[{index}]", limit=MAX_LOCAL_READY_ARGV_TOKEN_BYTES)
        for index, item in enumerate(value)
    ]
    if sum(len(item.encode("utf-8")) for item in argv) > MAX_LOCAL_READY_ARGV_BYTES:
        raise ContractError(f"{label} exceeds {MAX_LOCAL_READY_ARGV_BYTES} UTF-8 bytes")
    if Path(argv[0]).name.casefold() in _SHELL_COMMAND_NAMES:
        raise ContractError(f"{label} must not invoke a shell command")
    return argv


def _local_ready_worktree(value: object, root: Path, label: str) -> Path:
    """Resolve one existing local Git worktree outside the repository root."""

    rendered = _string(value, label, limit=MAX_LOCAL_READY_WORKTREE_BYTES)
    candidate = Path(rendered)
    if not candidate.is_absolute():
        raise ContractError(f"{label} must be an absolute path")
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as error:
        raise ContractError(f"{label} must name an existing local directory") from error
    if not resolved.is_dir():
        raise ContractError(f"{label} must name an existing local directory")
    if not ((resolved / ".git").is_file() or (resolved / ".git").is_dir()):
        raise ContractError(f"{label} must name a local Git worktree")
    if (
        resolved == root
        or resolved.is_relative_to(root)
        or root.is_relative_to(resolved)
    ):
        raise ContractError(f"{label} must be isolated from the repository root")
    return resolved


def compile_local_ready_launch_request(
    request: object,
    manifest: object,
    *,
    root: Path,
    guide_bytes: bytes | None = None,
) -> dict[str, object]:
    """Bind direct local launch descriptors to one exact ready layer.

    The returned structure contains only validated execution inputs.  It does
    not launch a process, create a worktree, append a graph event, or infer a
    command from guide prose.
    """

    compiled_manifest = validate_compiled_round_manifest(
        manifest, guide_bytes=guide_bytes
    )
    _request_within_budget(request, "local ready launch request")
    raw = _exact_keys(
        request,
        "local ready launch request",
        required={"schema", "manifest_digest", "launches"},
    )
    if raw["schema"] != LOCAL_READY_LAUNCH_REQUEST_SCHEMA:
        raise ContractError("local ready launch request has an unsupported schema")
    manifest_digest = _digest(raw["manifest_digest"], "manifest_digest")
    expected_manifest_digest = sha256_digest(compiled_manifest)
    if manifest_digest != expected_manifest_digest:
        raise ContractError("manifest_digest does not match the compiled manifest")
    try:
        resolved_root = root.resolve(strict=True)
    except OSError as error:
        raise ContractError("repository root must be an existing directory") from error
    if not resolved_root.is_dir():
        raise ContractError("repository root must be an existing directory")
    launches_value = raw["launches"]
    if not isinstance(launches_value, list):
        raise ContractError("launches must be an array")
    if not launches_value:
        raise ContractError("launches must not be empty")
    if len(launches_value) > MAX_LOCAL_READY_LAUNCHES:
        raise ContractError(f"launches exceeds {MAX_LOCAL_READY_LAUNCHES} item(s)")
    ready_layer = compiled_manifest["ready_layer"]
    assert isinstance(ready_layer, list)
    if not ready_layer:
        raise ContractError("compiled round manifest has no ready workstreams to run")
    launches: list[dict[str, object]] = []
    worktree_paths: list[Path] = []
    for index, value in enumerate(launches_value):
        item = _exact_keys(
            value,
            f"launches[{index}]",
            required={"workstream_id", "argv", "worktree"},
        )
        workstream_id = _workstream_id(item["workstream_id"])
        argv = _local_ready_argv(item["argv"], f"launches[{index}].argv")
        worktree = _local_ready_worktree(
            item["worktree"], resolved_root, f"launches[{index}].worktree"
        )
        for prior in worktree_paths:
            if (
                worktree == prior
                or worktree.is_relative_to(prior)
                or prior.is_relative_to(worktree)
            ):
                raise ContractError(
                    "launch worktrees must be distinct and must not be nested"
                )
        worktree_paths.append(worktree)
        launches.append(
            {
                "workstream_id": workstream_id,
                "argv": argv,
                "argv_digest": sha256_digest(argv),
                "worktree": str(worktree),
            }
        )
    identifiers = [str(item["workstream_id"]) for item in launches]
    if identifiers != ready_layer:
        raise ContractError(
            "launches must exactly match the compiled ready_layer in its canonical order"
        )
    return {
        "schema": LOCAL_READY_LAUNCH_REQUEST_SCHEMA,
        "manifest_digest": manifest_digest,
        "request_digest": sha256_digest(raw),
        "launches": launches,
    }


def compile_local_ready_process_receipt(
    *,
    manifest_digest: object,
    request_digest: object,
    outcome: object,
    processes: object,
) -> dict[str, object]:
    """Compile a process-only receipt for the local ready-layer runner."""

    checked_manifest_digest = _digest(manifest_digest, "manifest_digest")
    checked_request_digest = _digest(request_digest, "request_digest")
    if outcome not in {"succeeded", "failed", "spawn_failed"}:
        raise ContractError(
            "local ready process receipt outcome must be succeeded, failed, or spawn_failed"
        )
    if not isinstance(processes, list) or not processes:
        raise ContractError(
            "local ready process receipt processes must be a non-empty array"
        )
    if len(processes) > MAX_LOCAL_READY_LAUNCHES:
        raise ContractError(
            "local ready process receipt processes exceeds launch limit"
        )
    compiled_processes: list[dict[str, object]] = []
    seen: set[str] = set()
    for index, value in enumerate(processes):
        item = _exact_keys(
            value,
            f"processes[{index}]",
            required={
                "workstream_id",
                "argv_digest",
                "worktree",
                "started",
                "state",
                "exit_code",
            },
        )
        workstream_id = _workstream_id(item["workstream_id"])
        if workstream_id in seen:
            raise ContractError("local ready process receipt repeats a workstream")
        seen.add(workstream_id)
        argv_digest = _digest(item["argv_digest"], f"processes[{index}].argv_digest")
        worktree = _string(
            item["worktree"],
            f"processes[{index}].worktree",
            limit=MAX_LOCAL_READY_WORKTREE_BYTES,
        )
        if not Path(worktree).is_absolute():
            raise ContractError(f"processes[{index}].worktree must be an absolute path")
        started = item["started"]
        if not isinstance(started, bool):
            raise ContractError(f"processes[{index}].started must be a boolean")
        state = _string(item["state"], f"processes[{index}].state")
        if state not in {"exited", "failed", "cancelled", "spawn_failed"}:
            raise ContractError(f"processes[{index}].state is unsupported")
        exit_code = item["exit_code"]
        if exit_code is not None and (
            not isinstance(exit_code, int) or isinstance(exit_code, bool)
        ):
            raise ContractError(
                f"processes[{index}].exit_code must be an integer or null"
            )
        if state == "spawn_failed":
            if started or exit_code is not None:
                raise ContractError(
                    f"processes[{index}] spawn_failed must not claim a started process"
                )
        else:
            if not started or exit_code is None:
                raise ContractError(
                    f"processes[{index}] {state} must record a started process and exit code"
                )
            if state == "exited" and exit_code != 0:
                raise ContractError(f"processes[{index}] exited must have exit code 0")
            if state == "failed" and exit_code == 0:
                raise ContractError(
                    f"processes[{index}] failed must have a nonzero exit code"
                )
        compiled_processes.append(
            {
                "workstream_id": workstream_id,
                "argv_digest": argv_digest,
                "worktree": worktree,
                "started": started,
                "state": state,
                "exit_code": exit_code,
            }
        )
    if outcome == "succeeded" and any(
        item["state"] != "exited" for item in compiled_processes
    ):
        raise ContractError("a succeeded local runner receipt must contain only exits")
    if outcome == "spawn_failed" and not any(
        item["state"] == "spawn_failed" for item in compiled_processes
    ):
        raise ContractError("a spawn_failed receipt must record a spawn failure")
    if outcome == "failed" and not any(
        item["state"] in {"failed", "cancelled"} for item in compiled_processes
    ):
        raise ContractError(
            "a failed receipt must record a child failure or cancellation"
        )
    return {
        "schema": LOCAL_READY_PROCESS_RECEIPT_SCHEMA,
        "identity": {
            "manifest_digest": checked_manifest_digest,
            "request_digest": checked_request_digest,
        },
        "outcome": outcome,
        "processes": compiled_processes,
    }


def _attempt(value: object) -> dict[str, object]:
    common = {
        "attempt_id",
        "case_ids",
        "hypothesis_id",
        "hypothesis_digest",
        "hypothesis",
    }
    candidate = _mapping(value, "attempt")
    has_root_cause = bool({"root_cause_digest", "root_cause"} & set(candidate))
    has_approach = bool({"approach_digest", "approach"} & set(candidate))
    if has_root_cause and has_approach:
        raise ContractError(
            "attempt must carry exactly one strategy: root cause or approach"
        )
    if has_root_cause:
        strategy_name = "root_cause"
        strategy_label = "root cause"
        strategy_digest_field = "root_cause_digest"
        raw = _exact_keys(
            candidate,
            "attempt",
            required=common | {strategy_digest_field, strategy_name},
        )
    else:
        strategy_name = "approach"
        strategy_label = "approach"
        strategy_digest_field = "approach_digest"
        raw = _exact_keys(
            candidate,
            "attempt",
            required=common | {strategy_digest_field, strategy_name},
        )
    case_ids = _bounded_items(
        _strings(
            raw["case_ids"],
            "attempt.case_ids",
            minimum=1,
            limit=MAX_ATTEMPT_CASE_ID_BYTES,
        ),
        "attempt.case_ids",
        maximum_items=MAX_ATTEMPT_CASE_IDS,
        maximum_bytes=MAX_MANIFEST_IDENTIFIER_LIST_BYTES,
    )
    hypothesis = _string(
        raw["hypothesis"],
        "attempt.hypothesis",
        limit=MAX_ATTEMPT_STATEMENT_BYTES,
    )
    strategy = _string(
        raw[strategy_name],
        f"attempt.{strategy_name}",
        limit=MAX_ATTEMPT_STATEMENT_BYTES,
    )
    hypothesis_digest = _digest(raw["hypothesis_digest"], "attempt.hypothesis_digest")
    expected_hypothesis_digest = sha256_digest({"hypothesis": hypothesis})
    if hypothesis_digest != expected_hypothesis_digest:
        raise ContractError(
            "attempt.hypothesis_digest must match the supplied hypothesis statement"
        )
    expected_hypothesis_id = (
        "hyp_" + expected_hypothesis_digest.removeprefix("sha256:")[:16]
    )
    hypothesis_id = _string(
        raw["hypothesis_id"],
        "attempt.hypothesis_id",
        limit=MAX_ATTEMPT_IDENTIFIER_BYTES,
    )
    if hypothesis_id != expected_hypothesis_id:
        raise ContractError(
            "attempt.hypothesis_id must derive from the supplied hypothesis statement"
        )
    strategy_digest = _digest(
        raw[strategy_digest_field], f"attempt.{strategy_digest_field}"
    )
    expected_strategy_digest = sha256_digest({strategy_name: strategy})
    if strategy_digest != expected_strategy_digest:
        raise ContractError(
            f"attempt.{strategy_digest_field} must match the supplied "
            f"{strategy_label} statement"
        )
    result: dict[str, object] = {
        "attempt_id": _string(
            raw["attempt_id"],
            "attempt.attempt_id",
            limit=MAX_ATTEMPT_IDENTIFIER_BYTES,
        ),
        "case_ids": sorted(case_ids),
        "hypothesis_id": hypothesis_id,
        "hypothesis_digest": hypothesis_digest,
        "hypothesis": hypothesis,
    }
    result[strategy_digest_field] = strategy_digest
    result[strategy_name] = strategy
    return result


def canonical_attempt(value: object) -> dict[str, object]:
    """Validate one kind-specific attempt header for event and brief consumers."""

    return _attempt(value)


def _cards(value: object) -> list[dict[str, object]]:
    if not isinstance(value, list) or not value:
        raise ContractError("cards must be a non-empty array")
    if len(value) > MAX_WORKER_CARD_ITEMS:
        raise ContractError(f"cards exceeds {MAX_WORKER_CARD_ITEMS} item(s)")
    cards: list[dict[str, object]] = []
    ids: set[str] = set()
    total_bytes = 0
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"cards[{index}]",
            required={"id", "title", "instructions"},
            optional={"ownership", "record_required"},
        )
        identifier = _string(
            item["id"], f"cards[{index}].id", limit=MAX_MANIFEST_IDENTIFIER_BYTES
        )
        if not CARD_ID_PATTERN.fullmatch(identifier):
            raise ContractError(f"cards[{index}].id must be an IMPL card id")
        if identifier in ids:
            raise ContractError(f"cards repeats id {identifier}")
        ids.add(identifier)
        title = _string(item["title"], f"cards[{index}].title", limit=320)
        instructions = _strings(
            item["instructions"],
            f"cards[{index}].instructions",
            minimum=1,
            limit=2_000,
        )
        ownership = _handoff_paths(
            item.get("ownership", []),
            f"cards[{index}].ownership",
        )
        record_required = _record_required_keys(
            item.get("record_required", []),
            f"cards[{index}].record_required",
        )
        total_bytes += len(title.encode("utf-8")) + sum(
            len(item.encode("utf-8")) for item in instructions
        )
        cards.append(
            {
                "id": identifier,
                "title": title,
                "instructions": instructions,
                "ownership": ownership,
                "record_required": record_required,
            }
        )
    if total_bytes > MAX_CARD_TEXT_BYTES:
        raise ContractError(
            "cards exceed the minimal-brief byte budget; pass card requirements, not a guide"
        )
    return cards


def _reconcile_worker_brief_record_required(
    cards: Sequence[Mapping[str, object]],
    source_records: object | None,
) -> None:
    """Require worker keys to be the exact compiled guide-marker output.

    A brief is intentionally not handed guide bytes.  Its only lawful route for
    record evidence is the full, reconciled mapping emitted by the source-bound
    round manifest; carrying a manually typed card key would recreate the seam
    the manifest compiler closes.
    """

    actual = _record_required_policy(cards)
    if source_records is None:
        if actual:
            raise ContractError(
                "cards.record_required requires guide_record_required from the compiled round manifest"
            )
        return
    declared = _guide_record_declarations(source_records, "guide_record_required")
    expected = sorted(
        (
            {"card_id": str(item["card_id"]), "key": str(item["key"])}
            for item in declared
        ),
        key=lambda item: (item["card_id"], item["key"]),
    )
    selected_cards = {str(card["id"]) for card in cards}
    unexpected = [item for item in expected if item["card_id"] not in selected_cards]
    if unexpected:
        item = unexpected[0]
        raise ContractError(
            "guide_record_required: wrong-card mapping "
            f"{item['card_id']}/{item['key']} is not selected for this brief"
        )
    if actual != expected:
        raise ContractError(
            "cards.record_required must exactly match the compiled guide_record_required mapping"
        )


def _exact_base(value: object) -> dict[str, object]:
    raw = _exact_keys(value, "exact_base", required={"git_commit", "ref_set"})
    commit = _string(raw["git_commit"], "exact_base.git_commit")
    if not GIT_COMMIT_PATTERN.fullmatch(commit):
        raise ContractError("exact_base.git_commit must be a Git commit hash")
    ref_set = canonical_ref_set(raw["ref_set"], "exact_base.ref_set")
    return {
        "git_commit": commit,
        "ref_set": ref_set,
        "ref_set_digest": sha256_digest(ref_set),
        "provenance": (
            "orchestrator_asserted; the compiler validates shape and emits "
            "worker-local Git checks, but does not resolve lineage or snapshot authority"
        ),
        "verification": {
            "before_writing_commands": [
                "git rev-parse HEAD",
                'test -z "$(git status --porcelain)" || { echo BASE_DIRTY; exit 1; }',
                f"git merge-base --is-ancestor {commit} HEAD && echo BASE_OK || "
                "{ echo BASE_STALE; exit 1; }",
            ],
            "clean_worktree_rule": (
                "Proceed only when git status --porcelain is empty; any output is "
                "BASE_DIRTY and must stop the worker before it writes."
            ),
            "if_stale_without_own_commits": [
                f"git merge --ff-only {commit}",
                f"git checkout {commit}",
            ],
            "prohibition": "Do not use git reset --hard; it discards work silently.",
            "report_field": "Started from base: {the commit the agent verified BASE_OK against}",
        },
    }


def _workstream_id(value: object) -> str:
    """Validate the compact identifier used for the recoverable worker tag."""

    identifier = _string(value, "workstream_id", limit=32)
    if not WORKSTREAM_ID_PATTERN.fullmatch(identifier):
        raise ContractError(
            "workstream_id must be an uppercase letter followed by letters, digits, _ or -"
        )
    return identifier


def _output_contract(
    value: object,
    *,
    workstream_id: str,
    cards: Sequence[Mapping[str, object]],
    exact_base: Mapping[str, object],
    record_required: Sequence[Mapping[str, str]],
) -> dict[str, object]:
    """Compile the immutable commit/report protocol plus bounded card additions."""

    raw = _exact_keys(
        value,
        "output_contract",
        required={"additional_required"},
    )
    additional = _bounded_items(
        _strings(
            raw["additional_required"],
            "output_contract.additional_required",
            limit=MAX_OUTPUT_ITEM_BYTES,
        ),
        "output_contract.additional_required",
        maximum_items=MAX_OUTPUT_ITEMS,
        maximum_bytes=MAX_OUTPUT_BYTES,
    )
    card_ids = ", ".join(str(card["id"]) for card in cards)
    verification = exact_base["verification"]
    assert isinstance(verification, Mapping)
    report_field = verification["report_field"]
    assert isinstance(report_field, str)
    return {
        "workstream": {
            "id": workstream_id,
            "report_header": f"Workstream {workstream_id}: <name> — <status>",
        },
        "commit": {
            "required": True,
            "message_format": f"feat: <workstream summary> [{card_ids}]",
            "clean_status_command": "git status",
            "commit_hash_command": "git rev-parse HEAD",
            "protection_tag_template": f"impl-save/{workstream_id}-<commit hash>",
            "tag_command": (
                f'git tag "impl-save/{workstream_id}-$(git rev-parse HEAD)" HEAD'
            ),
            "existing_tag_rule": (
                "If the derived tag already exists, compare its commit with HEAD; "
                "reuse it only when they are equal, otherwise stop and report the "
                "collision. Never use git tag -f."
            ),
        },
        "report": {
            "required_fields": [
                "Commit: {git rev-parse HEAD hash}",
                "Protection tag: {derived tag name, or an equal existing tag}",
                report_field,
                "Per-card entries: DoD tally and actual targeted-test output",
                "Owned files: {paths, or none}",
                "Required sentences for files I do not own: {exact text + target file, or none}",
                "Ownership collision: {file I do not own + the minimal edit I applied + what it broke, or none}",
                "Deviations: {list or none}",
                "Blocked: {list or none}",
            ],
            "record_required": [dict(item) for item in record_required],
            "record_evidence_fence": (
                "<!-- start-impl-record-evidence: IMPL-N/key --> followed by a "
                "non-empty fenced Markdown block; preserve it unchanged in the final report"
            ),
            "additional_required": additional,
        },
    }


def _quality_plan(value: object) -> dict[str, list[str]]:
    raw = _exact_keys(
        value,
        "quality_plan",
        required={
            "targeted_card_tests",
            "affected_surface_gate",
            "cross_runtime_global_gate",
        },
    )
    result: dict[str, list[str]] = {}
    for field in (
        "targeted_card_tests",
        "affected_surface_gate",
        "cross_runtime_global_gate",
    ):
        label = f"quality_plan.{field}"
        result[field] = _bounded_items(
            _strings(raw[field], label, minimum=1, limit=MAX_QUALITY_COMMAND_BYTES),
            label,
            maximum_items=MAX_QUALITY_COMMANDS,
            maximum_bytes=MAX_QUALITY_PLAN_BYTES,
        )
    return result


def _evidence(value: object) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise ContractError("relevant_evidence must be an array")
    if len(value) > MAX_EVIDENCE_ITEMS:
        raise ContractError(f"relevant_evidence exceeds {MAX_EVIDENCE_ITEMS} item(s)")
    result: list[dict[str, str]] = []
    for index, raw in enumerate(value):
        item = _exact_keys(
            raw,
            f"relevant_evidence[{index}]",
            required={"kind", "value"},
        )
        result.append(
            {
                "kind": _string(
                    item["kind"], f"relevant_evidence[{index}].kind", limit=120
                ),
                "value": _string(
                    item["value"],
                    f"relevant_evidence[{index}].value",
                    limit=MAX_EVIDENCE_VALUE_BYTES,
                ),
            }
        )
    total = sum(
        len(item["kind"].encode("utf-8")) + len(item["value"].encode("utf-8"))
        for item in result
    )
    if total > MAX_EVIDENCE_BYTES:
        raise ContractError(
            f"relevant_evidence exceeds {MAX_EVIDENCE_BYTES} UTF-8 bytes"
        )
    return result


def _execution(value: object) -> dict[str, str]:
    raw = _exact_keys(
        value,
        "execution",
        required={
            "mode",
            "round_shape",
            "base_state",
            "cross_file_state",
            "prior_work_state",
            "integration_state",
        },
    )
    choices = {
        "mode": {"graph", "graphless"},
        "round_shape": {"parallel", "single"},
        "base_state": {"clean", "dirty", "stale"},
        "cross_file_state": {"none", "deferred"},
        "prior_work_state": {"new", "failed", "reworked"},
        "integration_state": {"candidate", "integrating", "verification"},
    }
    result: dict[str, str] = {}
    for field, allowed in choices.items():
        choice = _string(raw[field], f"execution.{field}")
        if choice not in allowed:
            raise ContractError(
                f"execution.{field} must be one of {', '.join(sorted(allowed))}"
            )
        result[field] = choice
    return result


def compile_worker_brief(request: object) -> dict[str, object]:
    """Compile only the dispatch material a worker may receive."""

    _request_within_budget(request, "worker brief request")
    raw = _exact_keys(
        request,
        "worker brief request",
        required={
            "guide",
            "workstream_id",
            "cards",
            "ownership",
            "exact_base",
            "quality_plan",
            "ledger_prohibition",
            "relevant_evidence",
            "output_contract",
            "handoff_requirements",
            "execution",
        },
        optional={"attempt", "schema_version", "guide_record_required"},
    )
    schema_version = raw.get("schema_version", 1)
    if (
        not isinstance(schema_version, int)
        or isinstance(schema_version, bool)
        or schema_version != 1
    ):
        raise ContractError("worker brief request has an unsupported schema_version")
    execution = _execution(raw["execution"])
    if execution["mode"] == "graphless":
        if "attempt" in raw:
            raise ContractError("graphless worker briefs must not carry an attempt")
        attempt: dict[str, object] | None = None
    else:
        if "attempt" not in raw:
            raise ContractError("graph worker briefs require an attempt header")
        attempt = _attempt(raw["attempt"])
    ownership_values = _bounded_items(
        _strings(raw["ownership"], "ownership", minimum=1, limit=512),
        "ownership",
        maximum_items=MAX_OWNERSHIP_ITEMS,
        maximum_bytes=MAX_OWNERSHIP_BYTES,
    )
    ownership = sorted(_path(item, "ownership") for item in ownership_values)
    if len(set(ownership)) != len(ownership):
        raise ContractError("ownership must not contain duplicates")
    ledger = _exact_keys(
        raw["ledger_prohibition"],
        "ledger_prohibition",
        required={"may_write", "rule"},
    )
    if ledger["may_write"] is not False:
        raise ContractError("workers may not write the lineage ledger")
    workstream_id = _workstream_id(raw["workstream_id"])
    guide = _handoff_guide(raw["guide"], "guide")
    cards = _cards(raw["cards"])
    _reconcile_worker_brief_record_required(cards, raw.get("guide_record_required"))
    for card in cards:
        card_id = card["id"]
        card_ownership = card["ownership"]
        assert isinstance(card_id, str)
        assert isinstance(card_ownership, list)
        for path in card_ownership:
            assert isinstance(path, str)
            if not any(_path_is_within(path, scope) for scope in ownership):
                raise ContractError(
                    f"cards.{card_id}.ownership: out_of_scope: {path} must be within "
                    "the workstream's exclusive ownership"
                )
    exact_base = _exact_base(raw["exact_base"])
    handoff_requirements = _handoff_requirements(
        raw["handoff_requirements"], "handoff_requirements"
    )
    evidence = _evidence(raw["relevant_evidence"])
    if execution["prior_work_state"] != "new" and not any(
        item["kind"] == "prior_attempt" for item in evidence
    ):
        raise ContractError(
            "failed or reworked worker briefs require prior_attempt evidence"
        )
    record_required = _record_required_policy(cards)
    output = _output_contract(
        raw["output_contract"],
        workstream_id=workstream_id,
        cards=cards,
        exact_base=exact_base,
        record_required=record_required,
    )
    notes: list[str] = []
    launch_permitted = True
    if execution["round_shape"] == "parallel":
        notes.append("Parallel round: do not assume another worker's files or results.")
    if execution["base_state"] != "clean":
        launch_permitted = False
        notes.append("Refuse launch until the expected base is clean and verified.")
    if execution["cross_file_state"] == "deferred":
        notes.append("Defer unsafe cross-file work to the orchestrator.")
    if execution["prior_work_state"] == "failed":
        notes.append(
            "Prior failure needs new targeted evidence, not a reused conclusion."
        )
    if execution["prior_work_state"] == "reworked":
        notes.append("Reworked output still needs fresh targeted test evidence.")
    if execution["integration_state"] == "integrating":
        notes.append(
            "Integration is orchestrator-only; return a candidate, not a ledger event."
        )
    if execution["integration_state"] == "verification":
        notes.append("Verification is separate; do not claim verified or released.")
    if execution["mode"] == "graphless":
        notes.append("Graphless execution has no attempt or ledger event.")
    quality = _quality_plan(raw["quality_plan"])
    brief: dict[str, object] = {
        "schema": WORKER_BRIEF_SCHEMA,
        "guide": guide,
        "attempt": attempt,
        "cards": cards,
        "ownership": ownership,
        "exact_base": exact_base,
        "quality_ladder": {
            "card": quality["targeted_card_tests"],
            "after_merged_workstream": quality["affected_surface_gate"],
            "finalization_or_cross_cutting_boundary": quality[
                "cross_runtime_global_gate"
            ],
            "worker_runnable_rungs": ["card"],
            "orchestrator_only_rungs": [
                "after_merged_workstream",
                "finalization_or_cross_cutting_boundary",
            ],
        },
        "ledger_prohibition": {
            "may_write": False,
            "rule": _string(
                ledger["rule"],
                "ledger_prohibition.rule",
                limit=MAX_LEDGER_RULE_BYTES,
            ),
        },
        "relevant_evidence": evidence,
        "output_contract": output,
        "handoff_contract": {
            "schema": WORKSTREAM_HANDOFF_SCHEMA,
            **handoff_requirements,
            "record_required": record_required,
        },
        "safeguards": [
            "Verify the expected base before writing; refuse a stale or dirty base.",
            "Edit only owned paths; the sole exception is a minimal build/import restoration that your change broke, reported as Ownership collision.",
            "Do not write .review-lineage or claim verification.",
            "Do not re-propose a prior attempt recorded in relevant evidence; change the hypothesis or applicable strategy and produce fresh targeted evidence.",
            "Return actual targeted-test output; a bare success claim is insufficient.",
            "Never overwrite or delete an impl-save tag; stop and report a tag collision.",
            "Run only card-targeted tests; merged and final gates are orchestrator work.",
            "Stop and ask the user before expanding a root cause beyond the card's scope.",
        ],
        "execution_branch": {
            **execution,
            "launch_permitted": launch_permitted,
            "notes": notes,
        },
    }
    if worker_brief_bytes(brief) > MAX_WORKER_BRIEF_BYTES:
        raise ContractError(
            f"worker brief exceeds {MAX_WORKER_BRIEF_BYTES} UTF-8 bytes"
        )
    return brief


def worker_brief_bytes(brief: object) -> int:
    """Return the exact UTF-8 size of one structured dispatch payload."""

    return len(canonical_json(brief).encode("utf-8"))


def load_json(path: Path) -> object:
    """Read a bounded JSON input with a deterministic error."""

    try:
        with path.open("rb") as handle:
            payload = handle.read(MAX_JSON_INPUT_BYTES + 1)
    except FileNotFoundError as error:
        raise ContractError(f"missing JSON file: {path}") from error
    except OSError as error:
        raise ContractError(f"could not read JSON file: {path}") from error
    if len(payload) > MAX_JSON_INPUT_BYTES:
        raise ContractError(f"JSON input exceeds {MAX_JSON_INPUT_BYTES} bytes")
    try:
        return json.loads(payload)
    except (
        json.JSONDecodeError,
        UnicodeDecodeError,
        RecursionError,
        ValueError,
    ) as error:
        detail = error.msg if isinstance(error, json.JSONDecodeError) else str(error)
        raise ContractError(f"invalid JSON in {path}: {detail}") from error


def write_prepared_json(
    target: PreparedExternalOutput, value: object, *, canonical: bool = False
) -> None:
    """Create deterministic JSON through a stable external parent descriptor.

    Creation is exclusive, so a pre-existing hard link cannot name a repository
    inode. Reopening the parent by no-follow descriptors and matching its inode
    rejects a swapped directory before the final ``openat`` can write there.
    """

    rendered = (
        canonical_json(value)
        if canonical
        else json.dumps(value, ensure_ascii=False, indent=2)
    )
    parent_descriptor = _open_directory_without_symlinks(target.parent)
    try:
        identity = os.fstat(parent_descriptor)
        if (identity.st_dev, identity.st_ino) != (
            target.parent_device,
            target.parent_inode,
        ):
            raise ContractError("output parent changed after external-output preflight")
        descriptor = os.open(
            target.basename,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0),
            0o600,
            dir_fd=parent_descriptor,
        )
    except FileExistsError as error:
        raise ContractError(
            f"output file already exists and will not be overwritten: {target.path}"
        ) from error
    except OSError as error:
        raise ContractError(f"could not create output file: {target.path}") from error
    finally:
        os.close(parent_descriptor)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(f"{rendered}\n")
    except OSError as error:
        raise ContractError(f"could not create output file: {target.path}") from error
