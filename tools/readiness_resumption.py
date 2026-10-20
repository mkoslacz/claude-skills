"""Validate the one committed report-readiness GLOBAL_GATE recovery act."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any, NoReturn

from tools import report_preflight

KIND = "report-readiness-global-gate-resumption-v1"
LABEL = "Global-gate resumption"
SCOPE = "same guide; all unverified cards; no imported verdicts"
REFUSAL = "missing-wave-gate-status"


def reference(text: str) -> str | None:
    """Read the single visible standalone recovery reference, if present."""
    from tools import resource_resumption

    return resource_resumption.reference(text)


def _act_field(section: str, label: str, *, quoted: bool = False) -> str:
    from tools.round_close import RoundCloseError

    values: list[str] = re.findall(
        rf"^\*\*{re.escape(label)}:\*\* (.+)$", section, re.MULTILINE
    )
    if len(values) != 1:
        raise RoundCloseError(
            "report readiness resumption: missing or duplicate " + label
        )
    value = values[0]
    if quoted:
        if re.fullmatch(r"`[^`\n]+`", value) is None:
            raise RoundCloseError(
                "report readiness resumption: "
                + label
                + " must be one backticked value"
            )
        return value[1:-1]
    return value


def _committed_artifact(
    root: Path,
    *,
    first_write: str,
    field: Callable[..., str],
    label: str,
) -> tuple[str, str]:
    from tools import round_close as close

    named = field(label, quoted=True)
    physical, current = close._committed_text(root, named)
    commit = field(label + " commit")
    digest = field(label + " SHA256")
    if (
        close.FULL_SHA.fullmatch(commit) is None
        or re.fullmatch(r"[0-9a-f]{64}", digest) is None
    ):
        raise close.RoundCloseError(
            "report readiness resumption: "
            + label
            + " needs an exact commit and SHA256"
        )
    close.git(root, "readiness/ancestry", "merge-base", "--is-ancestor", commit, "HEAD")
    close.git(
        root,
        "readiness/act-order",
        "merge-base",
        "--is-ancestor",
        commit,
        first_write,
    )
    blob = close._committed_blob(root, commit, physical, label="readiness/artifact")
    if hashlib.sha256(blob).hexdigest() != digest or blob != current.encode():
        raise close.RoundCloseError(
            "report readiness resumption: " + label + " committed bytes differ"
        )
    return close.canonical_ref(physical), current


def _blocked_card_errors(root: Path, guide: str, report: str, text: str) -> list[str]:
    from tools import round_close as close

    guard = report_preflight._guard()
    _, guide_text = close._committed_text(root, guide)
    guide_artifact, _ = guard._artifact_from_text(guide, guide_text)
    verification, _ = guard._artifact_from_text(report, text)
    errors: list[str] = []
    if guide_artifact.errors:
        errors.extend(guide_artifact.errors)
    if verification.errors:
        errors.extend(verification.errors)
    expected = {card.key for card in guide_artifact.cards}
    if not expected:
        errors.append("report readiness resumption: guide has no target cards")
    if verification.verifications != dict.fromkeys(expected, "not checked"):
        errors.append(
            "report readiness resumption: blocked verification must leave every guide card not checked"
        )
    if verification.findings or verification.carried_ivs:
        errors.append(
            "report readiness resumption: blocked verification cannot import findings or target IVs"
        )
    return errors


def read(root: Path, ref: str, *, live: bool = False) -> dict[str, Any]:
    """Validate an immutable readiness act and the exact blocked report it names."""
    from tools import round_close as close

    root = root.resolve()

    def refuse(reason: str) -> NoReturn:
        raise close.RoundCloseError("report readiness resumption: " + reason)

    path, separator, identifier = ref.rpartition("#")
    if separator != "#" or re.fullmatch(r"RESUME-\d+", identifier) is None:
        refuse("expected an exact path#RESUME-nn")
    if (
        re.fullmatch(r"docs/(?:plumbrule/)?audits/operator-decisions-[^/]+\.md", path)
        is None
    ):
        refuse("act must be an exact operator-decisions audit path")
    physical_act, text = close._committed_text(root, path)
    head = close.git(root, "readiness/head", "rev-parse", "HEAD")
    first_write = close._adding_commit(root, head, physical_act)
    if (
        close._committed_blob(
            root, first_write, physical_act, label="readiness/first-write"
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
        return _act_field(sections[0], label, quoted=quoted)

    for label, expected in (
        ("Status", "approved"),
        ("Kind", KIND),
        ("Readiness refusal", REFUSAL),
        ("Scope", SCOPE),
    ):
        if field(label) != expected:
            refuse(label + " differs from the narrow report-readiness retry contract")
    if field("Failed global checks", quoted=True) != "holistic audit":
        refuse("only the incomplete holistic audit may remain")
    message = field("Operator message")
    if re.fullmatch(r"msg_[0-9a-f-]+ — \d{4}-\d\d-\d\dT[^ ]+ — .+", message) is None:
        refuse("Operator message needs the exact native item, timestamp and quote")

    guide = close.canonical_ref(field("Guide", quoted=True))
    _, guide_text = close._committed_text(root, guide)
    spent_text = field("Spent delivery rounds")
    bound_text = field("Round bound")
    if re.fullmatch(r"[1-9]\d*", spent_text) is None:
        refuse("Spent delivery rounds must be positive")
    if re.fullmatch(r"[1-9]\d*", bound_text) is None:
        refuse("Round bound must be positive")
    spent, bound = int(spent_text), int(bound_text)
    if spent > bound:
        refuse("spent delivery rounds exceed the unchanged bound")

    record: dict[str, Any] = {
        "kind": KIND,
        "decision": ref,
        "guide": guide,
        "round_bound": bound,
        "spent_delivery_rounds": spent,
        "failed_global_checks": ("holistic audit",),
        "refusal": REFUSAL,
    }
    report, report_text = _committed_artifact(
        root,
        first_write=first_write,
        field=field,
        label="Blocked verification",
    )
    implementation, implementation_text = _committed_artifact(
        root,
        first_write=first_write,
        field=field,
        label="Latest implementation",
    )
    source = close.BACKTICKED.findall(close._field(report_text, "Source") or "")
    if len(source) != 3 or tuple(map(close.canonical_ref, source[:2])) != (
        guide,
        implementation,
    ):
        refuse("blocked report must name the exact guide and latest implementation")
    previous = close.canonical_ref(source[2])
    moment_previous = close._field(
        "\n".join(
            report_preflight._section(
                report_preflight._visible(report_text), "## Verification moment"
            )
        ),
        "Previous verification-chain head",
    )
    if (
        moment_previous is None
        or close.canonical_ref(moment_previous.strip("`")) != previous
    ):
        refuse("blocked report must bind its exact previous verification head")
    close._committed_text(root, previous)

    implementation_source = close.BACKTICKED.findall(
        close._field(implementation_text, "Source") or ""
    )
    if len(implementation_source) != 2 or tuple(
        map(close.canonical_ref, implementation_source)
    ) != (guide, previous):
        refuse("latest implementation does not follow the blocked report's P2 head")
    for label, artifact_text in (
        ("Blocked verification", report_text),
        ("Latest implementation", implementation_text),
    ):
        order = close.DELIVERY_ROUND_FIELD.search(artifact_text)
        if order is None or (int(order[1]), int(order[2])) != (spent, bound):
            refuse(label + " does not bind the exact spent delivery round and bound")
    try:
        global_checks = report_preflight.verification_global_checks(report_text)
    except report_preflight.DraftError as error:
        refuse("blocked verification has invalid global-check evidence: " + str(error))
    if global_checks != (True, True, False):
        refuse("only the holistic audit may be incomplete")
    rows = [
        report_preflight._guard()._cells(line)
        for line in report_preflight._section(
            report_preflight._visible(report_text), "## Global checks"
        )
        if line.startswith("|")
    ]
    if not any(row[:2] == ["holistic audit", "NOT RUN"] for row in rows):
        refuse("blocked report has no holistic-audit NOT RUN row")
    wave_errors = report_preflight.wave_gate_status_errors(
        report_text, root=root, artifact_path=report, guide=guide_text
    )
    if not any(
        "the round record carries no wave gate exit status" in error
        for error in wave_errors
    ):
        refuse("blocked report has no visible wave-gate readiness block")
    defects = _blocked_card_errors(root, guide, report, report_text)
    if defects:
        refuse("; ".join(defects))

    terminal = field("Terminal evidence", quoted=True)
    terminal_digest = field("Terminal evidence SHA256")
    if (
        not Path(terminal).is_absolute()
        or re.fullmatch(r"[0-9a-f]{64}", terminal_digest) is None
    ):
        refuse("Terminal evidence needs an absolute path and SHA256")
    if live:
        try:
            terminal_bytes = Path(terminal).read_bytes()
        except OSError as error:
            refuse("Terminal evidence bytes are unavailable: " + str(error))
        if hashlib.sha256(terminal_bytes).hexdigest() != terminal_digest:
            refuse("Terminal evidence bytes differ")
        terminal_text = terminal_bytes.decode("utf-8", errors="replace")
        if (
            "stop_reason: global gate" not in terminal_text
            or "failed_global_checks: holistic audit" not in terminal_text
        ):
            refuse("Terminal evidence does not prove the exact GLOBAL_GATE stop")
    record["report"] = report
    record["implementation_report"] = implementation
    record["implementation_order"] = spent
    record["terminal_evidence"] = terminal
    record["terminal_evidence_sha256"] = terminal_digest
    return record


def report_errors(
    text: str,
    root: Path,
    *,
    ref: str | None = None,
    artifact_path: str | None = None,
) -> list[str]:
    """Bind a repair report to the exact readiness act and full unverified scope."""
    from tools import resource_resumption, round_close as close

    root = root.resolve()
    try:
        act_ref = reference(text) if ref is None else ref
        source = close.BACKTICKED.findall(close._field(text, "Source") or "")
        if act_ref is None:
            if len(source) in (2, 3) and "-verify-report-" in source[-1]:
                _, feedback = close._committed_text(root, source[-1])
                feedback_sources = close.BACKTICKED.findall(
                    close._field(feedback, "Source") or ""
                )
                if not feedback_sources or close.canonical_ref(
                    feedback_sources[0]
                ) != close.canonical_ref(source[0]):
                    return []
                _, guide_text = close._committed_text(root, source[0])
                wave_errors = report_preflight.wave_gate_status_errors(
                    feedback,
                    root=root,
                    artifact_path=source[-1],
                    guide=guide_text,
                )
                if any(
                    "the round record carries no wave gate exit status" in error
                    for error in wave_errors
                ) and report_preflight.verification_global_checks(feedback) != (
                    True,
                    True,
                    True,
                ):
                    raise close.RoundCloseError(
                        "report-readiness-blocked feedback requires its exact Global-gate resumption"
                    )
            return []
        act = read(root, act_ref)
        if (
            len(source) not in (2, 3)
            or close.canonical_ref(source[0]) != act["guide"]
            or close.canonical_ref(source[-1]) != act["report"]
        ):
            raise close.RoundCloseError(
                "report readiness resumption: report must name the exact guide and blocked feedback"
            )
        guard = report_preflight._guard()
        _, guide_text = close._committed_text(root, source[0])
        guide_artifact, _ = guard._artifact_from_text(source[0], guide_text)
        expected = {card.key for card in guide_artifact.cards}
        if len(source) == 2:
            report, _ = guard._artifact_from_text(
                artifact_path or "docs/impl-guides/readiness-impl-report-draft.md", text
            )
            if set(report.results) != expected:
                raise close.RoundCloseError(
                    "report readiness resumption: implementation must re-evidence every guide card"
                )
            if resource_resumption.reference(text) != act_ref:
                raise close.RoundCloseError(
                    "report readiness resumption: implementation feedback must carry the exact act"
                )
            wave_errors = report_preflight.wave_gate_status_errors(
                text,
                root=root,
                artifact_path=artifact_path
                or "docs/impl-guides/readiness-impl-report-draft.md",
                guide=guide_text,
            )
            if wave_errors:
                raise close.RoundCloseError("; ".join(wave_errors))
            expected_round = act["spent_delivery_rounds"] + 1
        else:
            implementation_path, implementation_text = close._committed_text(
                root, source[1]
            )
            if reference(implementation_text) != act_ref:
                raise close.RoundCloseError(
                    "report readiness resumption: implementation and verification must bind the same act"
                )
            implementation_errors = report_errors(
                implementation_text, root, ref=act_ref
            )
            if implementation_errors:
                raise close.RoundCloseError(
                    "report readiness resumption: successor implementation is invalid: "
                    + "; ".join(implementation_errors)
                )
            wave_errors = report_preflight.wave_gate_status_errors(
                implementation_text,
                root=root,
                artifact_path=implementation_path,
                guide=guide_text,
            )
            if wave_errors:
                raise close.RoundCloseError("; ".join(wave_errors))
            expected_round = act["spent_delivery_rounds"] + 1
        order = close.DELIVERY_ROUND_FIELD.search(text)
        if order is None or (int(order[1]), int(order[2])) != (
            expected_round,
            act["round_bound"],
        ):
            raise close.RoundCloseError(
                "report readiness resumption: resumed report must spend the next existing delivery round"
            )
        return []
    except (OSError, ValueError, TypeError) as error:
        return [str(error)]
