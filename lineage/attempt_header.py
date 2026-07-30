"""Parse one immutable attempt header from a registered implementation guide.

The parser consumes one raw byte buffer.  Its raw-byte digest is the same
definition used for registered artifacts, so the returned statements are bound
to the exact guide revision rather than to a caller's transcription.
"""

from __future__ import annotations

import re
from pathlib import Path

from .snapshot import _sha256_bytes


_DIGEST_PATTERN = re.compile(r"sha256:[0-9a-f]{64}\Z")
_WORKSTREAM_PATTERN = re.compile(
    r"^## Workstream (?P<id>[A-Z][A-Z0-9_-]{0,31}) — (?P<name>\S.*)$"
)
_FIELD_PATTERN = re.compile(
    r"^\*\*(?P<label>Attempt|Hypothesis ID|Root cause digest|Approach digest|"
    r"Hypothesis|Root cause|Approach):\*\*(?P<space> ?)(?P<value>.*)$"
)
_BARE_TOKEN_PATTERN = re.compile(r"[^\s`]+\Z")
_CODE_SPAN_PATTERN = re.compile(r"`(?P<token>[^`\s]+)`\Z")
_COMMON_LABELS = {"Attempt", "Hypothesis ID", "Hypothesis"}
_ROOT_CAUSE_LABELS = {"Root cause digest", "Root cause"}
_APPROACH_LABELS = {"Approach digest", "Approach"}
_CONTINUED_DIGEST_LABELS = {"Root cause digest", "Approach digest"}


class GuideAttemptHeaderError(ValueError):
    """Raised when a guide cannot authoritatively supply one attempt header."""


def _raw_guide_bytes(path: Path, expected_digest: str) -> tuple[bytes, str]:
    """Read a guide once and bind that exact byte buffer to its registered digest."""

    if not isinstance(expected_digest, str) or not _DIGEST_PATTERN.fullmatch(
        expected_digest
    ):
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_INVALID_GUIDE_DIGEST")
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise GuideAttemptHeaderError(
            f"GUIDE_ATTEMPT_HEADER_UNREADABLE:{path.name}"
        ) from error
    actual_digest = _sha256_bytes(raw)
    if actual_digest != expected_digest:
        raise GuideAttemptHeaderError(
            "GUIDE_ATTEMPT_HEADER_BYTES_MISMATCH:"
            f"expected={expected_digest};actual={actual_digest}"
        )
    return raw, actual_digest


def _source_string(value: str, label: str) -> str:
    """Reject rather than normalize source text whose bytes determine a digest."""

    if not value or value != value.strip() or "\x00" in value:
        raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}")
    return value


def _header_region(text: str, workstream_id: str) -> list[str]:
    if not isinstance(workstream_id, str) or not re.fullmatch(
        r"[A-Z][A-Z0-9_-]{0,31}", workstream_id
    ):
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_INVALID_WORKSTREAM")
    lines = text.splitlines()
    starts = [
        index
        for index, line in enumerate(lines)
        if (match := _WORKSTREAM_PATTERN.fullmatch(line)) is not None
        and match["id"] == workstream_id
    ]
    if not starts:
        raise GuideAttemptHeaderError(
            f"GUIDE_ATTEMPT_HEADER_WORKSTREAM_MISSING:{workstream_id}"
        )
    if len(starts) != 1:
        raise GuideAttemptHeaderError(
            f"GUIDE_ATTEMPT_HEADER_WORKSTREAM_AMBIGUOUS:{workstream_id}"
        )
    start = starts[0] + 1
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## ") or lines[index].startswith("### "):
            end = index
            break
    return lines[start:end]


def _token(value: str, label: str) -> str:
    """Return one source token written bare or as exactly one code span."""

    _source_string(value, label)
    match = _CODE_SPAN_PATTERN.fullmatch(value)
    if match is not None:
        return match["token"]
    if _BARE_TOKEN_PATTERN.fullmatch(value) is not None:
        return value
    raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}")


def _code_span_token(value: str, label: str) -> str:
    """Return one source token that is written as exactly one code span."""

    _source_string(value, label)
    match = _CODE_SPAN_PATTERN.fullmatch(value)
    if match is None:
        raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}")
    return match["token"]


def _continued_token(region: list[str], index: int, label: str) -> str:
    """Accept the one historical continuation grammar without skipping lines."""

    try:
        value = region[index + 1]
    except IndexError as error:
        raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}") from error
    return _code_span_token(value, label)


def _fields(region: list[str]) -> dict[str, tuple[str, str | None]]:
    """Read literal field values and only the two registered continuation forms."""

    values: dict[str, tuple[str, str | None]] = {}
    for index, line in enumerate(region):
        match = _FIELD_PATTERN.fullmatch(line)
        if match is None:
            continue
        label = match["label"]
        if label in values:
            raise GuideAttemptHeaderError(
                f"GUIDE_ATTEMPT_HEADER_DUPLICATE:{label}"
            )
        value = match["value"]
        if match["space"]:
            source_value = _source_string(value, label)
            if label == "Hypothesis ID" and source_value.endswith(" —"):
                values[label] = (
                    source_value,
                    _continued_token(region, index, label),
                )
                continue
            values[label] = (source_value, None)
            continue
        if value:
            raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}")
        if label == "Hypothesis ID" or label in _CONTINUED_DIGEST_LABELS:
            values[label] = (value, _continued_token(region, index, label))
            continue
        raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_INVALID:{label}")
    return values


def _require_labels(values: dict[str, tuple[str, str | None]], labels: set[str]) -> None:
    for label in sorted(labels):
        if label not in values:
            raise GuideAttemptHeaderError(f"GUIDE_ATTEMPT_HEADER_MISSING:{label}")


def _canonical_digest(value: object) -> str:
    """Use the one lineage digest convention without parsing a JSON string twice."""

    # Import lazily: `lineage.model` imports this parser only from its dedicated
    # write path, while the parser itself is also useful before that write.
    from .model import sha256

    return sha256(value)


def _hypothesis_identity(value: str, continuation: str | None) -> tuple[str, str]:
    """Parse either canonical inline identity or the registered legacy split."""

    if continuation is None:
        if value.count(" — ") != 1:
            raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_INVALID:Hypothesis ID")
        hypothesis_id, hypothesis_digest = value.split(" — ")
        return (
            _token(hypothesis_id, "Hypothesis ID"),
            _token(hypothesis_digest, "Hypothesis ID"),
        )
    if not value.endswith(" —"):
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_INVALID:Hypothesis ID")
    return _code_span_token(value[: -len(" —")], "Hypothesis ID"), continuation


def _digest_value(value: str, continuation: str | None, label: str) -> str:
    if continuation is not None:
        return continuation
    return _token(value, label)


def parse_bound_attempt_header(
    guide_file: Path | str, guide_digest: str, workstream_id: str
) -> dict[str, str]:
    """Return a digest-checked defect or capability header for one workstream.

    The returned strings are copied from the verified source buffer unchanged.
    No caller-supplied statement participates in this result.
    """

    raw, actual_digest = _raw_guide_bytes(Path(guide_file), guide_digest)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_INVALID_UTF8") from error
    values = _fields(_header_region(text, workstream_id))
    _require_labels(values, _COMMON_LABELS)
    has_root_cause = bool(_ROOT_CAUSE_LABELS & set(values))
    has_approach = bool(_APPROACH_LABELS & set(values))
    if has_root_cause and has_approach:
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_MIXED_STRATEGY")
    if not has_root_cause and not has_approach:
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_MISSING_STRATEGY")
    strategy_kind = "root_cause" if has_root_cause else "approach"
    strategy_labels = _ROOT_CAUSE_LABELS if has_root_cause else _APPROACH_LABELS
    _require_labels(values, strategy_labels)

    hypothesis = values["Hypothesis"][0]
    expected_hypothesis_digest = _canonical_digest({"hypothesis": hypothesis})
    hypothesis_id, hypothesis_digest = _hypothesis_identity(
        *values["Hypothesis ID"]
    )
    if hypothesis_digest != expected_hypothesis_digest:
        raise GuideAttemptHeaderError(
            "GUIDE_ATTEMPT_HEADER_DIGEST_MISMATCH:hypothesis"
        )
    expected_hypothesis_id = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
    if hypothesis_id != expected_hypothesis_id:
        raise GuideAttemptHeaderError("GUIDE_ATTEMPT_HEADER_ID_MISMATCH:hypothesis")

    strategy_label = "Root cause" if strategy_kind == "root_cause" else "Approach"
    strategy_digest_label = (
        "Root cause digest" if strategy_kind == "root_cause" else "Approach digest"
    )
    strategy = values[strategy_label][0]
    strategy_digest = _digest_value(
        *values[strategy_digest_label], strategy_digest_label
    )
    if strategy_digest != _canonical_digest({strategy_kind: strategy}):
        raise GuideAttemptHeaderError(
            f"GUIDE_ATTEMPT_HEADER_DIGEST_MISMATCH:{strategy_kind}"
        )
    return {
        "guide_digest": actual_digest,
        "workstream_id": workstream_id,
        "attempt_id": _token(values["Attempt"][0], "Attempt"),
        "hypothesis_id": hypothesis_id,
        "hypothesis_digest": hypothesis_digest,
        "hypothesis": hypothesis,
        "strategy_kind": strategy_kind,
        "strategy_digest": strategy_digest,
        "strategy": strategy,
    }


__all__ = ["GuideAttemptHeaderError", "parse_bound_attempt_header"]
