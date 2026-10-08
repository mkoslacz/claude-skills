"""Implementation report authorship, embedded in the report, never a state store.

The drafter proposes; the final owner records decisions over exact report bytes.
Native launch receipts and the existing cardless resolver own model evidence.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Any

from markdown_it import MarkdownIt

from tools import claude_models, launch_preconditions as routes
from tools.protected_runtime_record import (
    _duplicate_free,
    _reject_constant,
    read_launch_coordinates,
)

SCHEMA = "implementation-report-authorship-v1"
HEADING = "Implementation report authorship"
ROLES = {"drafter": "mechanical evidence gathering", "signer": "synthesis/integration"}


class AuthorshipError(ValueError):
    """A named refusal before publication."""


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _sections(text: str, heading: str) -> list[tuple[int, int]]:
    tokens = MarkdownIt("commonmark").parse(text)
    starts = [
        (token.map[0], tokens[i + 1].content)
        for i, token in enumerate(tokens)
        if token.type == "heading_open"
        and token.tag == "h2"
        and token.level == 0
        and token.map is not None
    ]
    return [
        (start, starts[i + 1][0] if i + 1 < len(starts) else len(text.splitlines()))
        for i, (start, title) in enumerate(starts)
        if title == heading
    ]


def payload(text: str) -> dict[str, Any] | None:
    spans = _sections(text, HEADING)
    if not spans:
        return None
    if len(spans) != 1:
        raise AuthorshipError("REPORT_AUTHORSHIP_SHAPE: duplicate authorship section")
    start, end = spans[0]
    body = "\n".join(text.splitlines()[start + 1 : end]).strip()
    tokens = MarkdownIt("commonmark").parse(body)
    if len(tokens) != 1 or tokens[0].type != "fence" or tokens[0].info != "json":
        raise AuthorshipError("REPORT_AUTHORSHIP_SHAPE: expected one JSON fence")
    try:
        value = json.loads(
            tokens[0].content,
            object_pairs_hook=_duplicate_free,
            parse_constant=_reject_constant,
        )
    except ValueError as error:
        raise AuthorshipError(f"REPORT_AUTHORSHIP_SHAPE: {error}") from error
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise AuthorshipError("REPORT_AUTHORSHIP_SHAPE: wrong schema")
    return value


def content_digest(text: str) -> str:
    # The cost producer binds its own complete artifact, including authorship.
    # Excluding that generated section here avoids a circular pair of digests.
    lines = text.splitlines()
    spans = _sections(text, HEADING) + _sections(text, "Runtime cost receipt")
    for start, end in sorted(spans, reverse=True):
        del lines[start:end]
    return _digest("\n".join(lines).rstrip() + "\n")


def embed(text: str, record: Mapping[str, Any]) -> str:
    lines = text.splitlines()
    for start, end in reversed(_sections(text, HEADING)):
        del lines[start:end]
    at = next((i for i, line in enumerate(lines) if line == "## Handoff"), len(lines))
    lines[at:at] = [f"## {HEADING}", "", "```json", _json(record), "```", ""]
    rendered = "\n".join(lines).rstrip() + "\n"
    if _sections(rendered, "Runtime cost receipt"):
        from tools.durable_projection import _receipt_fences, artifact_content_digest

        fences = _receipt_fences(rendered)
        if len(fences) != 1:
            raise AuthorshipError("REPORT_AUTHORSHIP_COST: expected one cost receipt")
        match = fences[0]
        body = re.sub(
            r'("artifact_sha256":")[^"\n]+(")',
            lambda m: m[1] + artifact_content_digest(rendered) + m[2],
            match.group("body"),
        )
        rendered = (
            rendered[: match.start("body")] + body + rendered[match.end("body") :]
        )
    return rendered


def resolve_route(
    role: str,
    runtime: str,
    *,
    catalogue: Path | None = None,
    probes: Path | None = None,
    contract: str | None = None,
) -> dict[str, Any]:
    if role not in ROLES:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROLE: expected drafter or signer")
    contract = contract or routes.read_runtime_contract()
    alternative = role == "drafter" and runtime == "claude-code"
    reason = re.search(r"^\*\*Report drafter reason:\*\* (.+)$", contract, re.M)
    if alternative and reason is None:
        raise AuthorshipError("REPORT_DRAFTER_CALIBRATION: missing operator reason")
    pair = None
    if alternative:
        # This scoped operator choice does not alter the ordinary card alternative.
        arm = _drafter_arm(contract)
        model, effort = claude_models.resolve(
            arm.model, arm.effort, claude_models.capture(catalogue, probes)
        )
        pair = f"{model}:{effort}"
    result = routes.resolve_cardless_rung(
        contract,
        task_class=ROLES[role],
        runtime=runtime,
        selectors="model,effort",
        alternative=alternative,
        operator_pair=pair,
        reason=reason[1] if alternative and reason else None,
        catalogue=catalogue,
        claude_probes=probes,
    )
    if runtime == "codex" and catalogue is not None:
        result["catalogue"] = json.loads(catalogue.read_text())
    return result


def _drafter_arm(contract: str) -> routes.ClaudeArm:
    arms = routes.advisory_claude_column(contract).get("economy", ((),))[0]
    efforts = re.findall(
        r"^\| `economy` \| [^|\n]*report drafter effort `([^`]+)`",
        contract,
        re.M,
    )
    if len(arms) < 2 or arms[1] is None or len(efforts) != 1:
        raise AuthorshipError("REPORT_DRAFTER_CALIBRATION: missing report-only effort")
    return routes.ClaudeArm(arms[1].model, (efforts[0],))


def _validate_author(
    author: object, role: str, *, recheck_native: bool = False
) -> None:
    if not isinstance(author, Mapping) or set(author) != {
        "resolution",
        "launch_receipt",
    }:
        raise AuthorshipError(
            f"REPORT_AUTHORSHIP_ROLE: {role} needs resolution and launch_receipt"
        )
    r, receipt = author["resolution"], author["launch_receipt"]
    if not isinstance(r, Mapping) or not isinstance(receipt, Mapping):
        raise AuthorshipError("REPORT_AUTHORSHIP_SHAPE: unreadable author")
    runtime = r.get("runtime")
    if runtime not in {"claude-code", "codex"} or r.get("schema") != "cardless-rung-v1":
        raise AuthorshipError("REPORT_AUTHORSHIP_ROUTE: unregistered cardless route")
    if r.get("task_class") != ROLES[role] or r.get("authority") != (
        "evidence-only" if role == "drafter" else "final"
    ):
        raise AuthorshipError(
            f"REPORT_AUTHORSHIP_AUTHORITY: {role} has no required authority"
        )
    pair = r.get("resolved")
    arguments = r.get("arguments")
    if not isinstance(pair, Mapping) or not isinstance(arguments, Mapping):
        raise AuthorshipError(
            "ROUTING_EXPLICIT_PAIR_REQUIRED: missing report author selectors"
        )
    model, effort = pair.get("model"), pair.get("effort")
    effort_key = "effort" if runtime == "claude-code" else "reasoning_effort"
    if (
        not isinstance(model, str)
        or not isinstance(effort, str)
        or not effort
        or (arguments.get("model"), arguments.get(effort_key)) != (model, effort)
        or r.get("selectors") != ["model", "effort"]
    ):
        raise AuthorshipError(
            "ROUTING_EXPLICIT_PAIR_REQUIRED: report author inherits a coordinate"
        )
    contract = routes.read_runtime_contract()
    tier, profile = r.get("tier"), r.get("profile")
    from tools.tier_honouring import PROFILE_WORDS, TIER_WORDS

    if tier not in TIER_WORDS or profile not in PROFILE_WORDS:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROUTE: unknown rung")
    if role == "drafter" and (tier, profile) != ("economy", "default"):
        raise AuthorshipError(
            "REPORT_DRAFTER_CALIBRATION: draft has no economy evidence route"
        )
    if role == "signer":
        floor = routes.resolve_judgment_route(runtime, "standard", "promoted", contract)
        if (TIER_WORDS.index(tier), PROFILE_WORDS.index(profile)) < (
            TIER_WORDS.index(floor[0]),
            PROFILE_WORDS.index(floor[1]),
        ):
            raise AuthorshipError(
                "REPORT_SIGNER_BELOW_FLOOR: final signer is below its runtime floor"
            )
    if runtime == "claude-code":
        claude_models.require_pair(model, effort, r.get("model_evidence"))
        arms = routes.advisory_claude_column(contract)[tier][
            PROFILE_WORDS.index(profile)
        ]
        if role == "drafter":
            arms = (_drafter_arm(contract),)
            reason = re.search(r"^\*\*Report drafter reason:\*\* (.+)$", contract, re.M)
            if (
                r.get("alternative") is not True
                or reason is None
                or r.get("reason") != reason[1]
            ):
                raise AuthorshipError(
                    "REPORT_DRAFTER_CALIBRATION: missing recorded operator selection"
                )
        if not any(
            arm is not None
            and routes.model_at_or_above(model, arm.model)
            and effort in arm.efforts
            for arm in arms
        ):
            code = (
                "REPORT_SIGNER_BELOW_FLOOR"
                if role == "signer"
                else "REPORT_DRAFTER_CALIBRATION"
            )
            raise AuthorshipError(
                f"{code}: model/effort does not resolve to the declared rung"
            )
    else:
        catalogue = r.get("catalogue", {})
        if not isinstance(catalogue, Mapping):
            raise AuthorshipError("REPORT_AUTHORSHIP_ROUTE: missing Codex catalogue")
        transport = str(r.get("transport"))
        listing = catalogue if transport == "native" else catalogue.get("catalogue", {})
        expected = routes.resolve_codex_pair(
            tier, profile, listing, transport=transport, contract=contract
        )
        if (model, effort) != expected:
            raise AuthorshipError(
                "REPORT_AUTHORSHIP_ROUTE: Codex pair does not match its rung"
            )
    for field in ("no_history_run_id", "issued_at", "native_record", "launch_sha256"):
        if not isinstance(receipt.get(field), str) or not receipt[field]:
            raise AuthorshipError(f"REPORT_LAUNCH_RECEIPT_REQUIRED: no {field}")
    try:
        issued = datetime.fromisoformat(receipt["issued_at"].replace("Z", "+00:00"))
        if issued.tzinfo is None or not re.fullmatch(
            r"[0-9a-f]{64}", receipt["launch_sha256"]
        ):
            raise ValueError("expected timezone and SHA-256")
    except ValueError as error:
        raise AuthorshipError(f"REPORT_LAUNCH_RECEIPT_REQUIRED: {error}") from error
    if runtime == "claude-code":
        claude_models.require_pair(
            model, effort, r.get("model_evidence"), at=issued.timestamp() * 1000
        )
    if (receipt.get("accepted_model"), receipt.get("accepted_effort")) != (
        model,
        effort,
    ):
        raise AuthorshipError(
            "REPORT_LAUNCH_MISMATCH: requested and accepted coordinates differ"
        )
    if recheck_native:
        native = Path(receipt["native_record"])
        observed = read_launch_coordinates(runtime, native)
        # A signer records its receipt during its own still-growing transcript.
        # Bind native launch coordinates, not unrelated later tool output.
        if _digest(_json(observed)) != receipt["launch_sha256"]:
            raise AuthorshipError(
                "REPORT_LAUNCH_MISMATCH: native launch coordinates changed"
            )
        if any(receipt.get(key) != value for key, value in observed.items()):
            raise AuthorshipError(
                "REPORT_LAUNCH_MISMATCH: native receipt coordinates changed"
            )


def record_author(
    role: str, resolution: Mapping[str, Any], native: Path
) -> dict[str, Any]:
    if role not in ROLES:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROLE: expected drafter or signer")
    observed = read_launch_coordinates(str(resolution.get("runtime")), native)
    receipt = {
        **observed,
        "native_record": str(native.resolve()),
        "launch_sha256": _digest(_json(observed)),
    }
    author = {"resolution": dict(resolution), "launch_receipt": receipt}
    _validate_author(author, role, recheck_native=True)
    return author


def card_outcomes(text: str) -> dict[str, str]:
    from tools.report_preflight import _guard

    artifact, _ = _guard()._artifact_from_text(
        "docs/impl-guides/implementation-report.md", text
    )
    if artifact.errors or not artifact.results:
        raise AuthorshipError(
            "REPORT_SIGNER_DECISIONS: report needs valid, nonempty card outcomes"
        )
    return dict(artifact.results)


def errors(
    text: str, *, require_signer: bool = True, recheck_native: bool = False
) -> list[str]:
    try:
        record = payload(text)
        if record is None or "drafter" not in record:
            raise AuthorshipError(
                "REPORT_DRAFTER_REQUIRED: no recorded evidence-only drafter"
            )
        if set(record) - {"schema", "drafter", "signer", "decisions", "admission"}:
            raise AuthorshipError(
                "REPORT_AUTHORSHIP_SHAPE: unexpected authorship fields"
            )
        _validate_author(record["drafter"], "drafter", recheck_native=recheck_native)
        if "signer" not in record:
            if require_signer:
                raise AuthorshipError("REPORT_UNSIGNED_DRAFT: no recorded final signer")
            if "decisions" in record or "admission" in record:
                raise AuthorshipError(
                    "REPORT_UNSIGNED_DECISIONS: drafter cannot sign decisions"
                )
            return []
        _validate_author(record["signer"], "signer", recheck_native=recheck_native)
        d, s = record["drafter"]["launch_receipt"], record["signer"]["launch_receipt"]
        if d["no_history_run_id"] == s["no_history_run_id"]:
            raise AuthorshipError("REPORT_SIGNER_SESSION: signer needs its own launch")
        if (
            record["drafter"]["resolution"]["runtime"]
            != record["signer"]["resolution"]["runtime"]
        ):
            raise AuthorshipError(
                "REPORT_SIGNER_RUNTIME: report roles stay in the orchestrator family"
            )
        decisions = record.get("decisions")
        if not isinstance(decisions, Mapping) or set(decisions) != {
            "signer_run_id",
            "report_sha256",
            "card_outcomes",
        }:
            raise AuthorshipError(
                "REPORT_SIGNER_DECISIONS: missing explicit signer decisions"
            )
        if decisions["signer_run_id"] != s["no_history_run_id"]:
            raise AuthorshipError(
                "REPORT_SIGNER_DECISIONS: decisions belong to another launch"
            )
        if decisions["card_outcomes"] != card_outcomes(text):
            raise AuthorshipError(
                "REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome"
            )
        digest = content_digest(text)
        if decisions["report_sha256"] != digest:
            raise AuthorshipError(
                "REPORT_SIGNATURE_STALE: report differs from signed decisions"
            )
        admission = record.get("admission")
        if (
            not isinstance(admission, Mapping)
            or admission.get("report_sha256") != digest
            or (admission.get("preflight"), admission.get("finding_guard")) != (0, 0)
            or not re.fullmatch(r"[0-9a-f]{40}", str(admission.get("head", "")))
        ):
            raise AuthorshipError(
                "REPORT_DRAFT_NOT_ADMITTED: preflight and finding guard must pass"
            )
    except (ValueError, OSError, KeyError, TypeError) as error:
        return [str(error)]
    return []


def sign(
    text: str,
    *,
    author: Mapping[str, Any],
    decisions: Mapping[str, Any],
    admission: Mapping[str, Any],
) -> str:
    record = payload(text)
    defects = errors(text, require_signer=False)
    if defects or record is None:
        raise AuthorshipError("; ".join(defects))
    if "signer" in record:
        raise AuthorshipError("REPORT_ALREADY_SIGNED: correct an unsigned draft")
    rendered = embed(
        text,
        {
            **record,
            "signer": author,
            "decisions": dict(decisions),
            "admission": dict(admission),
        },
    )
    defects = errors(rendered, recheck_native=True)
    if defects:
        raise AuthorshipError("; ".join(defects))
    return rendered


def rule_commit(root: Path) -> str | None:
    """The actual commit introducing this owner; no future SHA or version pin."""
    result = subprocess.run(
        [
            "git",
            "log",
            "--diff-filter=A",
            "--format=%H",
            "--",
            "tools/implementation_authorship.py",
        ],
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return (
        result.stdout.splitlines()[-1]
        if result.returncode == 0 and result.stdout.strip()
        else None
    )
