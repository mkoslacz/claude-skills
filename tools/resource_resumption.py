"""Read an exact committed operator act for one resource GLOBAL_GATE retry.

No discovery, event file, accepted verdict, or mutable lifecycle report is added.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any, NoReturn

from tools import report_preflight
from tools.pre_admission_report import selects_pre_admission_blocked_form

LABEL = "Global-gate resumption"
KIND = "resource-global-gate-resumption-v1"
SCOPE = "same guide; all unverified cards; no imported verdicts"


def reference(text: str) -> str | None:
    """Only one visible standalone metadata line can carry the act reference."""
    from tools.round_close import RoundCloseError

    values = [
        line.removeprefix(f"**{LABEL}:** ")
        for line in report_preflight._visible(text)
        if line.startswith(f"**{LABEL}:** ")
    ]
    if not values:
        return None
    if len(values) != 1 or re.fullmatch(r"`[^`\n]+\.md#RESUME-\d+`", values[0]) is None:
        raise RoundCloseError(
            "resource resumption: expected one exact operator act reference"
        )
    return values[0][1:-1]


def read(
    root: Path,
    ref: str,
    *,
    live: bool = False,
    expected_kind: str | None = None,
) -> dict[str, Any]:
    """Validate immutable record identities; live pricing also checks real capacity."""
    from tools import round_close as close

    root = root.resolve()

    def refuse(reason: str) -> NoReturn:
        raise close.RoundCloseError("resource resumption: " + reason)

    path, separator, identifier = ref.rpartition("#")
    if separator != "#" or re.fullmatch(r"RESUME-\d+", identifier) is None:
        refuse("expected an exact path#RESUME-nn")
    if (
        re.fullmatch(r"docs/(?:plumbrule/)?audits/operator-decisions-[^/]+\.md", path)
        is None
    ):
        refuse("act must be an exact operator-decisions audit path")
    physical_act, text = close._committed_text(root, path)
    head = close.git(root, "resource/head", "rev-parse", "HEAD")
    first_write = close._adding_commit(root, head, physical_act)
    if (
        close._committed_blob(
            root, first_write, physical_act, label="resource/first-write"
        )
        != text.encode()
    ):
        refuse("operator act changed after its first committed write")
    sections = re.findall(
        rf"^## {re.escape(identifier)}\n(.*?)(?=^## |\Z)",
        "\n".join(report_preflight._visible(text)),
        re.MULTILINE | re.DOTALL,
    )
    if len(sections) != 1:
        refuse("missing or duplicate act heading")

    def field(label: str, *, quoted: bool = False) -> str:
        values: list[str] = re.findall(
            rf"^\*\*{re.escape(label)}:\*\* (.+)$", sections[0], re.MULTILINE
        )
        if len(values) != 1:
            refuse("missing or duplicate " + label)
        value = values[0]
        if quoted:
            if re.fullmatch(r"`[^`\n]+`", value) is None:
                refuse(label + " must be one backticked value")
            value = value[1:-1]
        return value

    kind = field("Kind")
    if expected_kind is not None and kind != expected_kind:
        refuse("act kind does not match the selected resumption route")
    from tools import readiness_resumption

    if kind == readiness_resumption.KIND:
        return readiness_resumption.read(root, ref, live=live)
    if kind != KIND:
        refuse("unsupported Global-gate resumption act kind")

    for label, expected in (
        ("Status", "approved"),
        ("Resource refusal", "min-free-bytes-reserve"),
        ("Scope", SCOPE),
    ):
        if field(label) != expected:
            refuse(label + " differs from the narrow resource retry contract")
    if field("Failed global checks", quoted=True) != "holistic audit":
        refuse("nonresource global gates cannot be waived")
    message = field("Operator message")
    if re.fullmatch(r"msg_[0-9a-f-]+ — \d{4}-\d\d-\d\dT[^ ]+ — .+", message) is None:
        refuse("Operator message needs the exact native item, timestamp and quote")
    guide = field("Guide", quoted=True)
    close._committed_text(root, guide)
    bound_text = field("Round bound")
    if re.fullmatch(r"[1-9]\d*", bound_text) is None:
        refuse("Round bound must be positive")
    record: dict[str, Any] = {
        "kind": KIND,
        "decision": ref,
        "guide": close.canonical_ref(guide),
        "round_bound": int(bound_text),
        "failed_global_checks": ("holistic audit",),
        "refusal": "min-free-bytes-reserve",
    }
    report_text = ""
    for label, key in (
        ("Blocked verification", "report"),
        ("Latest implementation", "implementation_report"),
    ):
        named = field(label, quoted=True)
        physical, current = close._committed_text(root, named)
        commit = field(label + " commit")
        digest = field(label + " SHA256")
        if (
            close.FULL_SHA.fullmatch(commit) is None
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            refuse(label + " needs an exact commit and SHA256")
        close.git(
            root, "resource/ancestry", "merge-base", "--is-ancestor", commit, "HEAD"
        )
        close.git(
            root,
            "resource/act-order",
            "merge-base",
            "--is-ancestor",
            commit,
            first_write,
        )
        blob = close._committed_blob(root, commit, physical, label="resource/artifact")
        if hashlib.sha256(blob).hexdigest() != digest or blob != current.encode():
            refuse(label + " committed bytes differ")
        record[key] = close.canonical_ref(physical)
        if key == "report":
            report_text = current
    source = close.BACKTICKED.findall(close._field(report_text, "Source") or "")
    if len(source) != 3 or tuple(map(close.canonical_ref, source[:2])) != (
        record["guide"],
        record["implementation_report"],
    ):
        refuse("blocked report guide or latest implementation differs")
    if report_preflight.verification_global_checks(report_text) != (True, True, False):
        refuse("only the holistic audit may remain incomplete")
    rows = [
        report_preflight._guard()._cells(line)
        for line in report_preflight._section(
            report_preflight._visible(report_text), "## Global checks"
        )
        if line.startswith("|")
    ]
    if not any(row[:2] == ["holistic audit", "NOT RUN"] for row in rows):
        refuse("a failed semantic holistic audit is not a resource refusal")
    if "min-free-bytes-reserve" not in report_text:
        refuse("blocked report has no named resource refusal")
    order = close.DELIVERY_ROUND_FIELD.search(report_text)
    if order is None:
        refuse("blocked report has no delivery round")
    record["implementation_order"] = int(order[1])
    required, observed = field("Required free bytes"), field("Observed free bytes")
    if any(
        re.fullmatch(r"[1-9]\d*", value) is None for value in (required, observed)
    ) or int(observed) < int(required):
        refuse("capacity must meet the unchanged allocation plus reserve")
    capacity_evidence = (
        close._field(report_text, "Managed-probe capacity evidence") or ""
    )
    required_match = re.search(
        r"required allocation plus reserve: ([\d,]+)", capacity_evidence
    )
    reserve_match = re.search(r"min_free_bytes=([\d,]+)", capacity_evidence)
    if (
        required_match is None
        or reserve_match is None
        or int(required_match[1].replace(",", "")) != int(required)
    ):
        refuse(
            "capacity must retain the blocked report's exact allocation plus reserve"
        )
    reserve = int(reserve_match[1].replace(",", ""))
    proof = field("Capacity proof", quoted=True)
    proof_digest = field("Capacity proof SHA256")
    terminal = field("Terminal evidence", quoted=True)
    terminal_digest = field("Terminal evidence SHA256")
    for label, named, digest in (
        ("Capacity proof", proof, proof_digest),
        ("Terminal evidence", terminal, terminal_digest),
    ):
        if (
            not Path(named).is_absolute()
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            refuse(label + " needs an absolute path and SHA256")
        if live and hashlib.sha256(Path(named).read_bytes()).hexdigest() != digest:
            refuse(label + " bytes differ")
    if live:
        capacity = json.loads(Path(proof).read_text())
        expected_capacity = {
            "old_verification": field("Blocked verification", quoted=True),
            "old_verification_sha256": field("Blocked verification SHA256"),
            "old_required_bytes": int(required),
            "free_bytes": int(observed),
        }
        if any(capacity.get(key) != value for key, value in expected_capacity.items()):
            refuse("capacity proof does not bind the blocked report and byte counts")
        if (
            capacity.get("original_refused_estimate_bytes", 0)
            + capacity.get("minimum_reserve_bytes", 0)
            != int(required)
            or capacity.get("minimum_reserve_bytes") != reserve
        ):
            refuse("capacity proof changed the allocation or reserve")
        if any(
            not isinstance(capacity.get(key), str) or capacity[key] not in message
            for key in ("operator_native_item", "operator_at", "operator_quote")
        ):
            refuse("capacity proof does not bind the operator message")
        if shutil.disk_usage(root).free < int(required):
            refuse(
                "current free capacity remains below unchanged allocation plus reserve"
            )
    return record


def report_errors(
    text: str, root: Path, *, artifact_path: str | None = None
) -> list[str]:
    """Validate a report's explicit durable act and exact recovery feedback."""
    from tools import round_close as close

    root = root.resolve()

    try:
        ref = reference(text)
        source = close.BACKTICKED.findall(close._field(text, "Source") or "")
        if ref is None:
            from tools import readiness_resumption

            if len(source) in (2, 3) and "-verify-report-" in source[-1]:
                _, feedback = close._committed_text(root, source[-1])
                feedback_sources = close.BACKTICKED.findall(
                    close._field(feedback, "Source") or ""
                )
                if not feedback_sources or close.canonical_ref(
                    feedback_sources[0]
                ) != close.canonical_ref(source[0]):
                    return []
            readiness_errors = readiness_resumption.report_errors(
                text, root, artifact_path=artifact_path
            )
            if readiness_errors:
                return readiness_errors
            if len(source) in (2, 3) and "-verify-report-" in source[-1]:
                _, feedback = close._committed_text(root, source[-1])
                if not selects_pre_admission_blocked_form(
                    feedback
                ) and report_preflight.verification_global_checks(feedback) != (
                    True,
                    True,
                    True,
                ):
                    raise close.RoundCloseError(
                        "resource-blocked feedback requires Global-gate resumption"
                    )
            return []
        act = read(root, ref)
        if act.get("kind") == "report-readiness-global-gate-resumption-v1":
            from tools import readiness_resumption

            return readiness_resumption.report_errors(
                text, root, ref=ref, artifact_path=artifact_path
            )
        if (
            len(source) not in (2, 3)
            or close.canonical_ref(source[0]) != act["guide"]
            or close.canonical_ref(source[-1]) != act["report"]
        ):
            raise close.RoundCloseError(
                "resource resumption: report must name the exact guide and blocked feedback"
            )
        guard = report_preflight._guard()
        _, guide_text = close._committed_text(root, source[0])
        guide, _ = guard._artifact_from_text(source[0], guide_text)
        _, blocked_text = close._committed_text(root, act["report"])
        blocked, _ = guard._artifact_from_text(act["report"], blocked_text)
        unverified = {
            card.key
            for card in guide.cards
            if blocked.verifications.get(card.key) != "verified"
        }
        if len(source) == 2:
            report, _ = guard._artifact_from_text(
                "docs/impl-guides/resource-impl-report-draft.md", text
            )
            if set(report.results) != unverified:
                raise close.RoundCloseError(
                    "resource resumption: implementation must re-evidence exactly every unverified guide card"
                )
        else:
            _, implementation = close._committed_text(root, source[1])
            if reference(implementation) != ref:
                raise close.RoundCloseError(
                    "resource resumption: verification and implementation must bind the same act"
                )
            report, _ = guard._artifact_from_text(
                artifact_path or "docs/impl-guides/resource-verify-report-draft.md",
                text,
            )
            if set(report.verifications) != unverified:
                raise close.RoundCloseError(
                    "resource resumption: verification must cover exactly every unverified guide card"
                )
        order = close.DELIVERY_ROUND_FIELD.search(text)
        if order is None or (int(order[1]), int(order[2])) != (
            act["implementation_order"] + 1,
            act["round_bound"],
        ):
            raise close.RoundCloseError(
                "resource resumption: resumed report must spend the next existing delivery round"
            )
        return []
    except (OSError, ValueError, TypeError) as error:
        return [str(error)]
