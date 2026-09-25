#!/usr/bin/env python3
"""Render the eight-field compact projection from committed evidence.

The renderer is intentionally a read-only boundary.  It reads one committed
authoritative Markdown artifact, validates the embedded
``runtime-cost-receipt-v1`` produced by :mod:`protected_runtime_record`, and
derives the cost vector from that receipt's event identities.  It does not
write a cache, ledger, receipt, or projection artifact.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.protected_runtime_record import (
    RUNTIME_COST_RECEIPT_SCHEMA,
    RuntimeCostReceiptError,
    _event_counts,
    parse_canonical_json,
    validate_runtime_cost_receipt,
)


PROJECTION_FIELDS = (
    "artifact_path",
    "artifact_commit",
    "artifact_sha256",
    "target_refs_and_counts",
    "highest_severity_rows",
    "gate_state",
    "cost_vector",
    "next_action",
)
COMMIT_RE = re.compile(r"[0-9a-f]{40}\Z")
DIGEST_RE = re.compile(r"(?:sha256:)?[0-9a-f]{64}\Z")
REF_RE = re.compile(r"(?P<path>[^`\s|]+\.md)#(?P<id>[A-Z]+-\d+)")
JSON_FENCE_RE = re.compile(r"```json[ \t]*\n(?P<body>.*?)\n```", re.DOTALL)
SEVERITY_RE = re.compile(
    r"\|\s*`?(?P<id>(?:CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|IV|OP|EFF)-\d+)`?\s*\|"
    r"(?P<row>[^\n]*)",
    re.MULTILINE,
)
SEVERITIES = ("critical", "high", "medium", "low")
BARE_ID_RE = re.compile(r"[A-Z]+-\d+")
# The lifecycle's grouped form, `path.md#{A-01,B-02}`, names each ID in path.
GROUPED_REF_RE = re.compile(
    r"(?P<path>[^`\s|,{]+\.md)#\{(?P<ids>[A-Z]+-\d+(?:\s*,\s*[A-Z]+-\d+)*)\}"
)
# A review report's own severity cell, e.g. `❌ crit.`, `⚠️ med.` or `💡 low`.
SEVERITY_CELL_RE = re.compile(
    r"[^A-Za-z]*(?P<word>critical|crit\.|high|medium|med\.|low)", re.IGNORECASE
)
SEVERITY_ABBREVIATIONS = {"crit.": "critical", "med.": "medium"}


class ProjectionRefused(ValueError):
    """The authoritative artifact cannot safely produce a compact projection."""


def _canonical(value: Mapping[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _normal_digest(value: object) -> str | None:
    if not isinstance(value, str) or DIGEST_RE.fullmatch(value) is None:
        return None
    return value.removeprefix("sha256:")


def _safe_artifact_path(path: str) -> str:
    candidate = Path(path)
    if (
        candidate.is_absolute()
        or "\\" in path
        or any(part in {"", ".", ".."} for part in candidate.parts)
    ):
        raise ProjectionRefused("artifact path must be repository-relative")
    return candidate.as_posix()


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ("git", "-C", str(root), *args),
        check=False,
        capture_output=True,
        shell=False,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise ProjectionRefused(
            f"Git evidence lookup failed: {detail or result.returncode}"
        )
    return result.stdout


def _committed_artifact(root: Path, path: str, commit: str) -> bytes:
    if COMMIT_RE.fullmatch(commit) is None:
        raise ProjectionRefused("artifact commit must be a full lowercase commit SHA")
    try:
        _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
        content = _git(root, "show", f"{commit}:{path}")
    except ProjectionRefused:
        raise
    try:
        tree_type = _git(root, "cat-file", "-t", f"{commit}:{path}").decode().strip()
    except ProjectionRefused:
        tree_type = ""
    if tree_type != "blob":
        raise ProjectionRefused("authoritative artifact is not a committed blob")
    current = root.joinpath(*path.split("/"))
    if not current.is_file() or current.read_bytes() != content:
        raise ProjectionRefused(
            "authoritative artifact is not byte-identical to its commit"
        )
    return content


def _commit_is_ancestor(root: Path, ancestor: str, commit: str) -> bool:
    if COMMIT_RE.fullmatch(ancestor) is None:
        return False
    result = subprocess.run(
        ("git", "-C", str(root), "merge-base", "--is-ancestor", ancestor, commit),
        check=False,
        capture_output=True,
        shell=False,
    )
    return result.returncode == 0


def _strict_json(body: str) -> Mapping[str, Any]:
    try:
        return parse_canonical_json(body + "\n")
    except (RuntimeCostReceiptError, ValueError) as error:
        raise ProjectionRefused(
            "embedded runtime cost receipt is malformed JSON"
        ) from error


def extract_runtime_cost_receipt(text: str) -> Mapping[str, Any]:
    """Read exactly one lower-case JSON fence carrying the runtime receipt."""

    matches = []
    for match in JSON_FENCE_RE.finditer(text):
        try:
            candidate = _strict_json(match.group("body"))
        except ProjectionRefused:
            # Another fence may hold any JSON; one naming the receipt schema
            # that does not parse canonically is a malformed receipt, never
            # an absent one.
            if RUNTIME_COST_RECEIPT_SCHEMA in match.group("body"):
                raise
            continue
        if candidate.get("schema") == RUNTIME_COST_RECEIPT_SCHEMA:
            matches.append(candidate)
    if len(matches) != 1:
        raise ProjectionRefused(
            "authoritative artifact must contain exactly one embedded runtime-cost-receipt-v1"
        )
    return matches[0]


def artifact_content_digest(text: str) -> str:
    """Digest artifact content with only the receipt's digest value blanked.

    A receipt cannot contain the digest of the bytes that contain the receipt
    without a circular fixed point.  The binding therefore hashes the complete
    committed artifact after replacing its own digest value with zeroes.  This
    keeps receipt edits covered while avoiding a fixed-point hash.  Full-blob
    digests are also accepted for legacy externally embedded payloads.
    """

    matches = list(JSON_FENCE_RE.finditer(text))
    receipt_matches = [
        match
        for match in matches
        if match.group("body").lstrip().startswith("{")
        and RUNTIME_COST_RECEIPT_SCHEMA in match.group("body")
    ]
    if len(receipt_matches) != 1:
        raise ProjectionRefused(
            "cannot derive artifact digest without one receipt fence"
        )
    match = receipt_matches[0]
    body = match.group("body")
    normalized_body, replacements = re.subn(
        r'("artifact_sha256":")(?:sha256:)?[0-9a-f]{64}(")([,}])',
        r"\1" + ("0" * 64) + r"\2\3",
        body,
    )
    if replacements != 1:
        raise ProjectionRefused("receipt digest field is not canonical")
    normalized = (
        text[: match.start("body")] + normalized_body + text[match.end("body") :]
    )
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _receipt_digest_matches(
    receipt: Mapping[str, Any], artifact: bytes, text: str
) -> bool:
    expected = _normal_digest(receipt.get("artifact_sha256"))
    if expected is None:
        return False
    full = hashlib.sha256(artifact).hexdigest()
    if expected == full:
        return True
    try:
        return expected == artifact_content_digest(text)
    except ProjectionRefused:
        return False


def _field(body: str, name: str) -> str:
    match = re.search(rf"^-\s+{re.escape(name)}:\s*(.+)$", body, re.MULTILINE)
    return match.group(1).strip() if match else ""


def _handoff(text: str) -> str:
    parts = re.split(r"^##\s+", text, flags=re.MULTILINE)
    for part in parts:
        if part.startswith("Handoff\n"):
            return part
    raise ProjectionRefused("authoritative artifact has no Handoff")


def _target_refs(handoff: str, artifact_path: str) -> dict[str, Any]:
    scope = GROUPED_REF_RE.sub(
        lambda group: ", ".join(
            f"{group['path']}#{identity.strip()}"
            for identity in group["ids"].split(",")
        ),
        _field(handoff, "Scope"),
    )
    refs: list[str] = []
    for item in scope.split(","):
        # A bare ID names the artifact's own finding, as the lifecycle reader has it.
        bare = item.strip().strip("`").strip()
        if BARE_ID_RE.fullmatch(bare):
            refs.append(f"{artifact_path}#{bare}")
            continue
        refs.extend(
            f"{match.group('path')}#{match.group('id')}"
            for match in REF_RE.finditer(item)
        )
    if len(refs) != len(set(refs)):
        raise ProjectionRefused(
            "authoritative Handoff Scope repeats a target reference"
        )
    return {"count": len(refs), "refs": refs}


def _severity_rows(text: str) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    for match in SEVERITY_RE.finditer(text):
        row = match.group("row")
        cells = [
            cell.group("word").lower()
            for cell in map(SEVERITY_CELL_RE.fullmatch, map(str.strip, row.split("|")))
            if cell is not None
        ]
        severity = (
            SEVERITY_ABBREVIATIONS.get(cells[0], cells[0])
            if cells
            else next(
                (
                    level
                    for level in SEVERITIES
                    if re.search(rf"\b{level}\b", row, re.I)
                ),
                None,
            )
        )
        if severity:
            found.append({"id": match.group("id"), "severity": severity})
    if not found:
        return []
    highest = min(SEVERITIES.index(item["severity"]) for item in found)
    return [item for item in found if SEVERITIES.index(item["severity"]) == highest]


def _cost_vector(receipt: Mapping[str, Any]) -> dict[str, Any]:
    local = receipt["local"]
    native = receipt["native"]
    events = receipt["events"]
    assert (
        isinstance(local, Mapping)
        and isinstance(native, Mapping)
        and isinstance(events, list)
    )
    cost: dict[str, Any] = {}
    if native.get("tokens") is not None:
        cost["tokens"] = native["tokens"]
    if native.get("money") is not None:
        cost["money"] = native["money"]
    cost["wall_clock"] = local["wall_clock_seconds"]
    counts = _event_counts([event for event in events if isinstance(event, Mapping)])
    cost["coordination"] = {
        **counts,
        "provenance": receipt["coordination"]["provenance"],
    }
    cost["prompt_context_bytes"] = {
        "prompt": local["prompt_bytes"],
        "context": local["context_bytes"],
        "provenance": "runtime-cost-receipt-v1.local",
    }
    return cost


def project_artifact(root: Path, artifact_path: str, commit: str) -> dict[str, Any]:
    """Return the exact eight-field projection for one committed artifact."""

    root = root.resolve()
    path = _safe_artifact_path(artifact_path)
    artifact = _committed_artifact(root, path, commit)
    try:
        text = artifact.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ProjectionRefused(
            "authoritative artifact is not UTF-8 Markdown"
        ) from error
    receipt = extract_runtime_cost_receipt(text)
    receipt_errors = validate_runtime_cost_receipt(receipt)
    receipt_commit = receipt.get("artifact_commit")
    if receipt_commit != commit and not _commit_is_ancestor(
        root, str(receipt_commit), commit
    ):
        receipt_errors.append(
            "runtime cost receipt artifact commit is not an ancestor of committed artifact"
        )
    if receipt_errors:
        # The digest may intentionally bind the receipt-stripped artifact; run
        # the semantic checks again with the known committed identity below.
        if not _receipt_digest_matches(receipt, artifact, text):
            raise ProjectionRefused("; ".join(receipt_errors))
        receipt_errors = [
            error for error in receipt_errors if "artifact digest differs" not in error
        ]
        if receipt_errors:
            raise ProjectionRefused("; ".join(receipt_errors))
    elif not _receipt_digest_matches(receipt, artifact, text):
        raise ProjectionRefused("runtime cost receipt artifact digest is stale")
    if receipt.get("artifact_path") != path:
        raise ProjectionRefused(
            "runtime cost receipt artifact path differs from requested artifact"
        )
    # The template's human-readable Cost vector bullet may accompany this valid,
    # digest-matched receipt. It supplies no projected value: missing, invalid or
    # stale receipt evidence has already refused above, and _cost_vector reads
    # only the receipt even when the bullet contradicts it (operator D1-A).
    handoff = _handoff(text)
    state = _field(handoff, "State")
    next_action = _field(handoff, "Next")
    if not state or not next_action:
        raise ProjectionRefused("authoritative Handoff lacks State or Next")
    digest = hashlib.sha256(artifact).hexdigest()
    projection: dict[str, Any] = {
        "artifact_path": path,
        "artifact_commit": commit,
        "artifact_sha256": f"sha256:{digest}",
        "target_refs_and_counts": _target_refs(handoff, path),
        "highest_severity_rows": _severity_rows(text),
        "gate_state": state,
        "cost_vector": _cost_vector(receipt),
        "next_action": next_action,
    }
    if tuple(projection) != PROJECTION_FIELDS:
        raise ProjectionRefused(
            "projection fields are not the exact eight-field schema"
        )
    return projection


# Short aliases make the read-only API convenient for callers without creating
# a second implementation or a stateful object.
project = project_artifact
validate_receipt = validate_runtime_cost_receipt


def _cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("artifact_positional", nargs="?")
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--artifact", dest="artifact")
    parser.add_argument("--artifact-path", dest="artifact_path")
    parser.add_argument("--path", dest="path")
    parser.add_argument("--commit", "--expected-commit", required=True)
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit canonical JSON (the default and only output format)",
    )
    args = parser.parse_args(argv)
    artifact = (
        args.artifact or args.artifact_path or args.path or args.artifact_positional
    )
    if not artifact:
        parser.error("an authoritative artifact path is required")
    try:
        result = project_artifact(args.root, artifact, args.commit)
    except (ProjectionRefused, RuntimeCostReceiptError, KeyError, TypeError) as error:
        print(f"projection refused: {error}", file=sys.stderr)
        return 2
    print(_canonical(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
