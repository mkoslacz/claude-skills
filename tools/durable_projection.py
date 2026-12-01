#!/usr/bin/env python3
"""Render the eight-field compact projection from committed evidence.

The renderer is intentionally a read-only boundary.  It reads one committed
authoritative Markdown artifact, validates the embedded
``runtime-cost-receipt-v1`` produced by :mod:`protected_runtime_record`, and
derives the cost vector from that receipt's event identities.  It does not
write a cache, ledger, receipt, or projection artifact.

Two artifact kinds project.  A lifecycle report projects its ``## Handoff``.
A terminal ledger, recognised only by the header ``tools/terminal_owner.py``
renders, has no Handoff: it projects its code-owned target proof, snapshot
and owner receipt, after each is checked against the protected admission and
native result it embeds.  A terminal ledger without the owner's receipt
predates that receipt and is refused; the full ledger stays authoritative.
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
    BOUND_SCHEMA,
    RUNTIME_COST_RECEIPT_SCHEMA,
    RuntimeCostReceiptError,
    _event_counts,
    _instant,
    parse_canonical_json,
    validate_record_bytes,
    validate_runtime_cost_receipt,
)
from tools.worker_terminal_record import CommittedReport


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
COMMITTED_BLOB_MODES = frozenset({"100644", "100755", "120000"})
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
# The exact header `tools/terminal_owner.py` renders; a hand-authored document
# titled "Terminal ledger" is not a terminal ledger. That module is not imported
# here: it imports this one through report_preflight.
TERMINAL_HEADER_RE = re.compile(
    r"# Terminal ledger\n\n\*\*State:\*\* (?P<state>success|blocked)\n"
    r"\*\*Admission HEAD:\*\* `(?P<head>[0-9a-f]{40})`\n\n"
)
TERMINAL_RESULT_SCHEMA = "review-cycle-terminal-result-v1"
TERMINAL_HEADINGS = (
    "## Target proof",
    "## Report inventory",
    "## Independent terminal assessment",
    "## Native terminal result",
    "## Protected independent admission",
    "## Runtime cost receipt",
)
TERMINAL_COSTS = frozenset({"tokens", "money", "wall clock", "coordination"})
TERMINAL_RECOVERY_HEADING = "## Prior aborted terminal execution"
TERMINAL_FENCE_RE = re.compile(r"\n```json\n(?P<body>[^\n]+)\n```\n")
TARGET_PROOF_RE = re.compile(
    r"\ntarget_refs: \[(?P<refs>[^\n\]]*)\]\n"
    r"target_open_refs: \[(?P<open>[^\n\]]*)\]\n"
)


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
    from tools.lifecycle_paths import (
        GitReadFailed,
        LifecyclePathError,
        blob_at,
        committed_modes,
        committed_physical_path,
        physical_path,
        read_artifact_bytes,
    )

    if COMMIT_RE.fullmatch(commit) is None:
        raise ProjectionRefused("artifact commit must be a full lowercase commit SHA")
    try:
        _git(root, "cat-file", "-e", f"{commit}^{{commit}}")
        modes = committed_modes(root, commit, path)
        physical = committed_physical_path(root, commit, path)
        content = blob_at(root, commit, physical)
    except ProjectionRefused:
        raise
    except GitReadFailed as error:
        raise ProjectionRefused(
            f"Git evidence lookup failed: {error.detail or error.returncode}"
        ) from error
    except LifecyclePathError as error:
        raise ProjectionRefused(f"Git evidence lookup failed: {error}") from error
    if modes[physical] not in COMMITTED_BLOB_MODES:
        raise ProjectionRefused("authoritative artifact is not a committed blob")
    try:
        current = read_artifact_bytes(root, physical_path(root, path))
    except (LifecyclePathError, OSError):
        current = None
    if current != content:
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


def _receipt_fences(text: str) -> list[re.Match[str]]:
    """JSON fences that parse canonically as a receipt, never a mere mention."""

    found = []
    for match in JSON_FENCE_RE.finditer(text):
        try:
            candidate = parse_canonical_json(match.group("body") + "\n")
        except ValueError:
            continue
        if candidate.get("schema") == RUNTIME_COST_RECEIPT_SCHEMA:
            found.append(match)
    return found


def artifact_content_digest(text: str) -> str:
    """Digest artifact content with only the receipt's digest value blanked.

    A receipt cannot contain the digest of the bytes that contain the receipt
    without a circular fixed point.  The binding therefore hashes the complete
    committed artifact after replacing its own digest value with zeroes.  This
    keeps receipt edits covered while avoiding a fixed-point hash.  Full-blob
    digests are also accepted for legacy externally embedded payloads.
    """

    receipt_matches = _receipt_fences(text)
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


def _terminal_json(
    sections: Mapping[str, str], heading: str
) -> tuple[str, Mapping[str, Any]]:
    """The section's one canonical JSON fence, as its bytes and its value."""

    match = TERMINAL_FENCE_RE.fullmatch(sections[heading])
    if match is None:
        raise ProjectionRefused(f"terminal ledger `{heading}` is not one JSON fence")
    payload = match.group("body") + "\n"
    try:
        return payload, parse_canonical_json(payload)
    except ValueError as error:
        raise ProjectionRefused(
            f"terminal ledger `{heading}` is not canonical JSON"
        ) from error


def _snapshot_value(snapshot: list[str], name: str) -> str:
    values = [
        line.removeprefix(f"{name}: ")
        for line in snapshot
        if line.startswith(f"{name}: ")
    ]
    if len(values) != 1 or not values[0].strip():
        raise ProjectionRefused(f"terminal ledger snapshot needs exactly one {name}")
    return values[0]


def _ref_list(value: str) -> list[str]:
    return [] if value in {"", "none"} else value.split(", ")


def _prior_terminal_cost(
    sections: Mapping[str, str],
    binding: Mapping[str, Any],
    launch: Mapping[str, Any],
    head: str,
) -> dict[str, Any] | None:
    """Check historical recovery bytes without reopening host-local evidence.

    Publication authenticates the retained native abort. The committed section
    carries the full dispatch envelope so its claim and measured costs remain
    verifiable against the new owner's admission after those host files expire.
    """
    if TERMINAL_RECOVERY_HEADING not in sections:
        return None
    _, bound = _terminal_json(sections, TERMINAL_RECOVERY_HEADING)
    encoded = json.dumps(
        bound,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode()
    envelope = bound.get("envelope")
    if (
        hashlib.sha256(encoded).hexdigest() != binding["envelope_sha256"]
        or bound.get("expected_base") != head
        or bound.get("source_tuple") != binding["source_tuple"]
        or not isinstance(envelope, Mapping)
    ):
        raise ProjectionRefused("terminal recovery differs from its admitted envelope")
    recovery = envelope.get("terminal_recovery")
    if not isinstance(recovery, Mapping) or recovery.get("schema") != (
        "terminal-abort-recovery-v1"
    ):
        raise ProjectionRefused("terminal recovery has no admitted transition")
    aborted = recovery.get("aborted")
    evidence = recovery.get("evidence")
    if (
        not isinstance(aborted, Mapping)
        or aborted.get("status") != "aborted"
        or not isinstance(aborted.get("owner"), str)
        or not aborted["owner"]
        or aborted["owner"] == launch["no_history_run_id"]
        or not isinstance(aborted.get("turn_id"), str)
        or not aborted["turn_id"]
        or not isinstance(aborted.get("reason"), str)
        or not aborted["reason"]
        or not isinstance(evidence, Mapping)
        or not evidence
        or any(
            not isinstance(path, str)
            or not path
            or not isinstance(digest, str)
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
            for path, digest in evidence.items()
        )
    ):
        raise ProjectionRefused("terminal recovery has malformed prior owner evidence")
    started, ended = (
        _instant(aborted.get("started_at")),
        _instant(aborted.get("aborted_at")),
    )
    costs = aborted.get("costs")
    if (
        started is None
        or ended is None
        or ended < started
        or not isinstance(costs, Mapping)
        or set(costs)
        != {
            "tokens_last_snapshot",
            "tokens_complete",
            "money",
            "wall_clock_seconds",
            "coordination_launches",
        }
        or type(costs.get("wall_clock_seconds")) not in {int, float}
        or costs.get("wall_clock_seconds")
        != round((ended - started).total_seconds(), 3)
        or type(costs.get("coordination_launches")) is not int
        or costs["coordination_launches"] != 1
        or costs.get("tokens_complete") is not False
        or costs.get("money") != "unavailable"
    ):
        raise ProjectionRefused(
            "terminal recovery cost differs from its aborted interval"
        )
    tokens = costs.get("tokens_last_snapshot")
    if tokens is not None and (
        not isinstance(tokens, Mapping)
        or any(type(value) is not int or value < 0 for value in tokens.values())
    ):
        raise ProjectionRefused("terminal recovery token snapshot is malformed")
    return {
        "owner": aborted["owner"],
        "scope": "additional prior aborted transport; not a delivery round",
        "provenance": "terminal-abort-recovery-v1 bound by protected envelope_sha256",
        **costs,
    }


def _terminal_projection(
    root: Path,
    text: str,
    header: re.Match[str],
    receipt: Mapping[str, Any],
    committed: CommittedReport,
) -> dict[str, Any]:
    """The target, gate, cost and next action of one code-rendered terminal ledger.

    Only code-owned sections are read: the model-authored assessment and native
    result are checked against each other and the admission, never projected.
    The ledger is committed history read at an explicit commit, so its own
    admission is validated in the committed-report context.
    """

    state, head = header.group("state"), header.group("head")
    lines = text.split("\n")
    # The model's assessment is the only free text, and it sits between the
    # third and fourth headings: each heading before it is its first occurrence
    # and each one after it its last, so a heading line the owner wrote cannot
    # move a boundary. Whatever lies between them must equal the native result.
    starts = []
    for index, heading in enumerate(TERMINAL_HEADINGS):
        found = [number for number, line in enumerate(lines) if line == heading]
        if not found:
            raise ProjectionRefused(f"terminal ledger has no `{heading}` line")
        starts.append(found[0] if index < 3 else found[-1])
    if starts != sorted(set(starts)):
        raise ProjectionRefused("terminal ledger sections are out of order")
    headings = list(TERMINAL_HEADINGS)
    recovery_starts = [
        number
        for number, line in enumerate(lines)
        if line == TERMINAL_RECOVERY_HEADING and starts[-2] < number < starts[-1]
    ]
    if len(recovery_starts) > 1:
        raise ProjectionRefused("terminal ledger repeats its prior aborted execution")
    if recovery_starts:
        headings.insert(-1, TERMINAL_RECOVERY_HEADING)
        starts.insert(-1, recovery_starts[0])
    sections = {
        heading: "\n".join(lines[start + 1 : end])
        for heading, start, end in zip(
            headings, starts, [*starts[1:], len(lines)], strict=True
        )
    }
    _, result = _terminal_json(sections, "## Native terminal result")
    costs = result.get("costs")
    if (
        result.get("schema") != TERMINAL_RESULT_SCHEMA
        or result.get("state") != state
        or not isinstance(costs, Mapping)
        or set(costs) != TERMINAL_COSTS
    ):
        raise ProjectionRefused(
            "terminal ledger native result does not match its header state"
        )
    if sections["## Independent terminal assessment"] != (
        "\n" + str(result.get("assessment")) + "\n"
    ):
        raise ProjectionRefused(
            "terminal ledger assessment differs from its native result"
        )
    payload, admission = _terminal_json(sections, "## Protected independent admission")
    errors = validate_record_bytes(
        payload, admitted_head=head, root=root, committed=committed
    )
    launch = admission.get("direct_launch_receipt")
    binding = admission.get("dispatch_payload_binding")
    if (
        errors
        or admission.get("schema") != BOUND_SCHEMA
        or not isinstance(launch, Mapping)
        or launch.get("expected_base") != head
        or not isinstance(binding, Mapping)
    ):
        raise ProjectionRefused(
            "terminal ledger protected admission is invalid: "
            + ("; ".join(errors) or "no bound dispatch at its Admission HEAD")
        )
    if _terminal_json(sections, "## Runtime cost receipt")[1] != receipt:
        raise ProjectionRefused("terminal ledger receipt is not its final section")
    prior_cost = _prior_terminal_cost(sections, binding, launch, head)
    launch_events = [{"id": f"launch:{launch['no_history_run_id']}", "kind": "launch"}]
    if prior_cost is not None:
        launch_events = [
            {"id": f"launch:{prior_cost['owner']}", "kind": "launch"},
            {"id": f"retry:{prior_cost['owner']}", "kind": "retry"},
            *launch_events,
        ]
    payload_bytes = binding["payload_bytes"]
    local = receipt["local"]
    if (
        receipt.get("artifact_commit") != head
        or receipt.get("events") != launch_events
        or local["prompt_bytes"]["value"] != payload_bytes
        or local["context_bytes"]["value"]
        != payload_bytes + sum(row["bytes"] for row in binding["source_tuple"])
    ):
        raise ProjectionRefused(
            "terminal ledger receipt does not bind its owner's admitted launch"
        )
    # The producer measures the wall clock from the admission start to the native
    # completion it names; the value must be that interval, never a free number.
    wall = local["wall_clock_seconds"]
    started_at = admission.get("admission_started_at")
    completed_at = wall["provenance"].removeprefix(
        f"native admission start {started_at} to native terminal completion "
    )
    started, completed = _instant(started_at), _instant(completed_at)
    if (
        completed_at == wall["provenance"]
        or started is None
        or completed is None
        or completed < started
        or wall["value"] != round((completed - started).total_seconds(), 3)
    ):
        raise ProjectionRefused(
            "terminal ledger receipt wall clock is not its owner's admission-to-"
            "completion interval"
        )
    proof = TARGET_PROOF_RE.fullmatch(sections["## Target proof"])
    if proof is None:
        raise ProjectionRefused("terminal ledger target proof is malformed")
    refs, open_refs = _ref_list(proof["refs"]), _ref_list(proof["open"])
    if (
        len(set(refs)) != len(refs)
        or len(set(open_refs)) != len(open_refs)
        or not set(open_refs) <= set(refs)
    ):
        raise ProjectionRefused(
            "terminal ledger target proof repeats or exceeds its targets"
        )
    snapshot = lines[: starts[0]]
    # The proof restates the snapshot's own open set; a proof that disagrees
    # with the phase pointers rendered beside it is not the producer's.
    pointer_open = _snapshot_value(snapshot, "target_open_refs")
    if not (pointer_open.startswith("[") and pointer_open.endswith("]")) or set(
        _ref_list(pointer_open[1:-1])
    ) != set(open_refs):
        raise ProjectionRefused(
            "terminal ledger target proof differs from its snapshot's target_open_refs"
        )
    blocked = "state: BLOCKED" in snapshot
    if state == "blocked":
        stop_reason = _snapshot_value(snapshot, "stop_reason")
        next_action = _snapshot_value(snapshot, "next_action")
        if (
            not blocked
            or set(_ref_list(_snapshot_value(snapshot, "cycle_target_refs")))
            != set(refs)
            or set(_ref_list(_snapshot_value(snapshot, "unresolved_target_refs")))
            != set(open_refs)
        ):
            raise ProjectionRefused(
                "terminal ledger target proof differs from its BLOCKED handover"
            )
        gate_state = f"blocked ({stop_reason})"
    elif blocked or open_refs:
        raise ProjectionRefused(
            "terminal ledger success carries open targets or a BLOCKED handover"
        )
    else:
        gate_state, next_action = "success", "none"
    return {
        "target_refs_and_counts": {
            "count": len(refs),
            "open": len(open_refs),
            "closed": len(refs) - len(open_refs),
            "refs": refs,
            "open_refs": open_refs,
        },
        # Rows come from the code-rendered prefix only, never model text.
        "highest_severity_rows": _severity_rows("\n".join(lines[: starts[2]])),
        "gate_state": gate_state,
        "cost_vector": {
            **_cost_vector(receipt),
            **(
                {"prior_aborted_terminal": prior_cost} if prior_cost is not None else {}
            ),
        },
        "next_action": next_action,
    }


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
    terminal = TERMINAL_HEADER_RE.match(text)
    if (
        terminal is not None
        and not _receipt_fences(text)
        and TERMINAL_HEADINGS[-1] not in text.split("\n")
    ):
        raise ProjectionRefused(
            "terminal ledger carries no runtime-cost-receipt-v1 of its owner's run "
            "(it predates that receipt); the full ledger is the authoritative evidence"
        )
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
    digest = hashlib.sha256(artifact).hexdigest()
    identity = {
        "artifact_path": path,
        "artifact_commit": commit,
        "artifact_sha256": f"sha256:{digest}",
    }
    if terminal is not None:
        projection: dict[str, Any] = {
            **identity,
            **_terminal_projection(
                root,
                text,
                terminal,
                receipt,
                CommittedReport(path=path, data=artifact, at=commit),
            ),
        }
    else:
        # The template's human-readable Cost vector bullet may accompany this
        # valid, digest-matched receipt. It supplies no projected value: missing,
        # invalid or stale receipt evidence has already refused above, and
        # _cost_vector reads only the receipt even when the bullet contradicts it
        # (operator D1-A).
        handoff = _handoff(text)
        state = _field(handoff, "State")
        next_action = _field(handoff, "Next")
        if not state or not next_action:
            raise ProjectionRefused("authoritative Handoff lacks State or Next")
        projection = {
            **identity,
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
