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
#: A report this small whose every card is `implemented` has nothing for the promoted
#: signer to judge that the staged readers do not read; its one author is a standard-tier
#: signer, with no separate drafter. Three cards, or any other outcome, keep the drafter
#: and the `standard/promoted` floor.
SINGLE_AUTHOR_CARDS = 2
SINGLE_AUTHOR_FLOOR = ("standard", "default")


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


def single_author_class(outcomes: Mapping[str, str]) -> bool:
    """Whether a report's own card-outcome map lets a standard-tier author sign it."""
    return 1 <= len(outcomes) <= SINGLE_AUTHOR_CARDS and all(
        outcome == "implemented" for outcome in outcomes.values()
    )


def _signer_floor(
    runtime: str, contract: str, outcomes: Mapping[str, str] | None
) -> tuple[str, str]:
    """The lowest rung a final signer may hold; the class lowers it for that class only.

    *outcomes* is the report's card-outcome map, read from its bytes: no map keeps the
    runtime floor, so a caller that has not read the report can never reach the class.
    """
    if outcomes is not None and single_author_class(outcomes):
        return SINGLE_AUTHOR_FLOOR
    return routes.resolve_judgment_route(runtime, "standard", "promoted", contract)


def resolve_route(
    role: str,
    runtime: str,
    *,
    catalogue: Path | None = None,
    probes: Path | None = None,
    contract: str | None = None,
    report: str | None = None,
    outcomes: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Resolve one report role's route; a signer's class reads a card-outcome map.

    The map is the *report*'s own outcomes when its text is given, else
    *outcomes*: a map predicted before the report exists. No map keeps the floor.
    """
    if role not in ROLES:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROLE: expected drafter or signer")
    if report is not None and outcomes is not None:
        raise AuthorshipError(
            "REPORT_SIGNER_DECISIONS: pass the report or its predicted outcomes, not both"
        )
    contract = contract or routes.read_runtime_contract()
    if role == "signer" and report is not None:
        outcomes = card_outcomes(report)
    if role == "signer" and outcomes is not None and single_author_class(outcomes):
        # The signer keeps its `final` authority; only its rung is the class floor.
        single = routes.resolve_cardless_rung(
            contract,
            task_class="coordination",
            runtime=runtime,
            selectors="model,effort",
            catalogue=catalogue,
            claude_probes=probes,
        )
        single.update(task_class=ROLES[role], authority="final")
        if runtime == "codex" and catalogue is not None:
            single["catalogue"] = json.loads(catalogue.read_text())
        return _with_claude_model_validity(single, runtime)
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
    signer_arm = _signer_arm(contract) if role == "signer" else None
    if (
        signer_arm is not None
        and runtime == "claude-code"
        and (result["tier"], result["profile"]) == ("standard", "promoted")
    ):
        # The promoted rung's model, at the effort only report signing reads.
        model, effort = claude_models.resolve(
            signer_arm.model, signer_arm.effort, result["model_evidence"]
        )
        result["resolved"] = {"model": model, "effort": effort}
        result["arguments"] = {"model": model, "effort": effort}
    if runtime == "codex" and catalogue is not None:
        result["catalogue"] = json.loads(catalogue.read_text())
    return _with_claude_model_validity(result, runtime)


def _with_claude_model_validity(result: dict[str, Any], runtime: str) -> dict[str, Any]:
    if runtime == "claude-code" and "model_evidence" in result:
        evidence = result["model_evidence"]
        claude_models.require_launch_margin(evidence)
        stale_at, seconds_left = claude_models.validity(evidence)
        result["model_evidence_stale_at"] = stale_at
        result["model_evidence_seconds_left"] = seconds_left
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


def _signer_arm(contract: str) -> routes.ClaudeArm | None:
    """The promoted rung's model at the report signer effort its row names, if any."""
    rungs = routes.advisory_claude_column(contract).get("standard", ())
    efforts = re.findall(
        r"^\| `standard` \| [^|\n]*→[^|\n]*report signer effort `([^`]+)`",
        contract,
        re.M,
    )
    if not efforts:
        return None
    arm = rungs[1][0] if len(rungs) > 1 and rungs[1] else None
    if len(efforts) != 1 or arm is None:
        raise AuthorshipError("REPORT_SIGNER_CALIBRATION: unreadable signer effort")
    return routes.ClaudeArm(arm.model, (efforts[0],))


def _git_text(root: Path, *args: str) -> str | None:
    result = subprocess.run(
        ["git", *args], cwd=root, text=True, capture_output=True, check=False
    )
    return result.stdout if result.returncode == 0 else None


def contract_identity(contract: str) -> dict[str, str]:
    """The contract a signer judged against: toolkit commit plus its SHA-256."""
    commit = (_git_text(routes.TOOLKIT_ROOT, "rev-parse", "HEAD") or "").strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise AuthorshipError(
            f"REPORT_CONTRACT_IDENTITY: the toolkit at {routes.TOOLKIT_ROOT} has no commit"
        )
    return {"toolkit_commit": commit, "runtime_execution_sha256": _digest(contract)}


def _identity_contract(identity: object) -> str:
    """The contract a recorded signing identity names, verified by its digest."""
    if (
        not isinstance(identity, Mapping)
        or set(identity) != {"toolkit_commit", "runtime_execution_sha256"}
        or not re.fullmatch(r"[0-9a-f]{40}", str(identity["toolkit_commit"]))
        or not re.fullmatch(r"[0-9a-f]{64}", str(identity["runtime_execution_sha256"]))
    ):
        raise AuthorshipError(
            "REPORT_CONTRACT_IDENTITY: malformed signing contract identity"
        )
    commit, path = identity["toolkit_commit"], routes.RUNTIME_CONTRACT_PATH
    contract = _git_text(routes.TOOLKIT_ROOT, "show", f"{commit}:{path}")
    if contract is None:
        raise AuthorshipError(
            f"REPORT_CONTRACT_IDENTITY: toolkit commit {commit} has no {path} here"
        )
    if _digest(contract) != identity["runtime_execution_sha256"]:
        raise AuthorshipError(
            f"REPORT_CONTRACT_IDENTITY: the recorded digest differs from {path} "
            f"at toolkit commit {commit}"
        )
    return contract


def _report_contract(
    root: Path, artifact_path: str, live: str, identity: object = None
) -> str:
    """The contract at the commit that added a committed report.

    A target whose history carries no contract (a consumer repository) is judged
    by the signing contract identity its report recorded, verified against the
    toolkit's history; a report signed before that identity existed is read
    against ``live``.
    """
    added = _git_text(
        root, "log", "--diff-filter=A", "--format=%H", "--", artifact_path
    )
    commit = added.splitlines()[-1] if added and added.strip() else None
    contract = (
        _git_text(root, "show", f"{commit}:references/runtime-execution.md")
        if commit
        else None
    )
    if contract is not None:
        return contract
    return live if identity is None else _identity_contract(identity)


def _authorship_subject(
    text: str, root: Path | None, artifact_path: str | None
) -> tuple[str, str, bool, bool]:
    """Use a report's introducing contract, or its committed predecessor's bytes.

    Returns the subject, its contract, whether it is an exempt legacy
    predecessor, and whether its authorship is committed history.
    """
    target_contract = root / "references/runtime-execution.md" if root else None
    live_contract = (
        target_contract.read_text(encoding="utf-8")
        if target_contract is not None and target_contract.is_file()
        else routes.read_runtime_contract()
    )
    if root is None or artifact_path is None:
        return text, live_contract, False, False
    path = Path(artifact_path)
    if path.is_absolute() or ".." in path.parts or not artifact_path:
        raise AuthorshipError("REPORT_AUTHORSHIP_CALIBRATION: invalid artifact path")
    relative = path.as_posix()
    from tools import round_close

    try:
        predecessor = round_close.superseded_report(text, strict=True)
    except round_close.RoundCloseError as error:
        if round_close.superseded_report(text) is not None:
            raise AuthorshipError(f"REPORT_SIGNATURE_STALE: {error}") from error
        predecessor = None
    if predecessor:
        prior = Path(predecessor)
        if not prior.is_absolute() and ".." not in prior.parts:
            prior_path = prior.as_posix()
            old = _git_text(root, "show", f"HEAD:{prior_path}")
            if old is not None and (
                round_close.head_correction(old, text)
                or round_close.measurement_supplement_correction(
                    old, text, old_path=prior_path
                )
            ):
                if not _sections(old, HEADING):
                    return old, live_contract, True, True
                contract = _report_contract(
                    root,
                    prior_path,
                    live_contract,
                    (payload(old) or {}).get("contract"),
                )
                return old, contract, False, True
    committed = _git_text(root, "show", f"HEAD:{relative}")
    if committed == text:
        contract = _report_contract(
            root, relative, live_contract, (payload(text) or {}).get("contract")
        )
        return text, contract, False, True
    return text, live_contract, False, False


def _signer_placement(
    resolution: Mapping[str, Any], contract: str
) -> dict[str, str] | None:
    pair = resolution.get("resolved")
    if not isinstance(pair, Mapping):
        return None
    model, effort = pair.get("model"), pair.get("effort")
    if not isinstance(model, str) or not isinstance(effort, str):
        return None
    from tools.tier_honouring import PROFILE_WORDS, TIER_WORDS

    column = routes.advisory_claude_column(contract)
    placed = routes._calibrated_rungs(column, PROFILE_WORDS, model, effort)
    signer_arm = _signer_arm(contract)
    if (
        signer_arm is not None
        and routes.model_at_or_above(model, signer_arm.model)
        and effort in signer_arm.efforts
    ):
        placed = [*placed, "standard/promoted"]
    if not placed:
        return None
    tier, profile = max(
        (rung.split("/", 1) for rung in placed),
        key=lambda rung: (TIER_WORDS.index(rung[0]), PROFILE_WORDS.index(rung[1])),
    )
    return {"tier": tier, "profile": profile}


def _validate_author(
    author: object,
    role: str,
    *,
    contract: str | None = None,
    recheck_native: bool = False,
    require_placement: bool = False,
    outcomes: Mapping[str, str] | None = None,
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
    contract = contract or routes.read_runtime_contract()
    tier, profile = r.get("tier"), r.get("profile")
    from tools.tier_honouring import PROFILE_WORDS, TIER_WORDS

    if tier not in TIER_WORDS or profile not in PROFILE_WORDS:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROUTE: unknown rung")
    if role == "drafter" and (tier, profile) != ("economy", "default"):
        raise AuthorshipError(
            "REPORT_DRAFTER_CALIBRATION: draft has no economy evidence route"
        )
    if role == "signer" and runtime == "codex":
        floor = _signer_floor(runtime, contract, outcomes)
        if (TIER_WORDS.index(tier), PROFILE_WORDS.index(profile)) < (
            TIER_WORDS.index(floor[0]),
            PROFILE_WORDS.index(floor[1]),
        ):
            raise AuthorshipError(
                "REPORT_SIGNER_BELOW_FLOOR: final signer is below its runtime floor"
            )
    if runtime == "claude-code":
        claude_models.require_pair(model, effort, r.get("model_evidence"))
        column = routes.advisory_claude_column(contract)
        rung_index = PROFILE_WORDS.index(profile)
        rungs = column.get(tier, ())
        if len(rungs) <= rung_index:
            raise AuthorshipError(
                "REPORT_AUTHORSHIP_ROUTE: Claude calibration has no declared signer rung"
            )
        arms = rungs[rung_index]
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
        if role == "drafter" and not any(
            arm is not None
            and routes.model_at_or_above(model, arm.model)
            and effort in arm.efforts
            for arm in arms
        ):
            raise AuthorshipError(
                "REPORT_DRAFTER_CALIBRATION: model/effort does not resolve to the declared rung"
            )
        if role == "signer":
            floor = _signer_floor(runtime, contract, outcomes)
            floor_position = (
                TIER_WORDS.index(floor[0]),
                PROFILE_WORDS.index(floor[1]),
            )
            placement = _signer_placement(r, contract)
            if (
                placement is None
                or (
                    TIER_WORDS.index(placement["tier"]),
                    PROFILE_WORDS.index(placement["profile"]),
                )
                < floor_position
            ):
                raise AuthorshipError(
                    "REPORT_SIGNER_BELOW_FLOOR: final signer is below its runtime floor"
                )
            placement_position = (
                TIER_WORDS.index(placement["tier"]),
                PROFILE_WORDS.index(placement["profile"]),
            )
            if placement_position < (
                TIER_WORDS.index(tier),
                PROFILE_WORDS.index(profile),
            ):
                raise AuthorshipError(
                    "REPORT_AUTHORSHIP_ROUTE: signer pair resolves below its declared rung"
                )
            recorded = r.get("placement")
            if require_placement and recorded is None:
                raise AuthorshipError(
                    "REPORT_AUTHORSHIP_ROUTE: signer calibrated placement is missing"
                )
            if recorded is not None and recorded != placement:
                raise AuthorshipError(
                    "REPORT_AUTHORSHIP_ROUTE: signer calibrated placement differs"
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
    role: str,
    resolution: Mapping[str, Any],
    native: Path,
    *,
    report: str | None = None,
) -> dict[str, Any]:
    """Record one author's native launch; a signer's floor may follow *report*'s outcomes."""
    if role not in ROLES:
        raise AuthorshipError("REPORT_AUTHORSHIP_ROLE: expected drafter or signer")
    outcomes = (
        card_outcomes(report) if role == "signer" and report is not None else None
    )
    observed = read_launch_coordinates(str(resolution.get("runtime")), native)
    receipt = {
        **observed,
        "native_record": str(native.resolve()),
        "launch_sha256": _digest(_json(observed)),
    }
    recorded_resolution = dict(resolution)
    if role == "signer" and resolution.get("runtime") == "claude-code":
        placement = _signer_placement(
            recorded_resolution, routes.read_runtime_contract()
        )
        if placement is not None:
            recorded_resolution["placement"] = placement
    author = {"resolution": recorded_resolution, "launch_receipt": receipt}
    _validate_author(
        author,
        role,
        recheck_native=True,
        require_placement=role == "signer"
        and resolution.get("runtime") == "claude-code",
        outcomes=outcomes,
    )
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
    text: str,
    *,
    require_signer: bool = True,
    recheck_native: bool = False,
    root: Path | None = None,
    artifact_path: str | None = None,
) -> list[str]:
    try:
        subject, contract, legacy_successor, committed = _authorship_subject(
            text, root, artifact_path
        )
        if legacy_successor:
            return []
        # The staged gate read committed authorship's native launch files when it
        # admitted it; a transcript cleaned up since cannot refuse it now.
        recheck_native = recheck_native and not committed
        record = payload(subject)
        try:
            report_outcomes: dict[str, str] | None = card_outcomes(subject)
        except AuthorshipError:
            # The decisions check below names an unreadable map; the floor stays strict.
            report_outcomes = None
        single = report_outcomes is not None and single_author_class(report_outcomes)
        if (record is None or "drafter" not in record) and not single:
            raise AuthorshipError(
                "REPORT_DRAFTER_REQUIRED: no recorded evidence-only drafter"
            )
        record = record or {"schema": SCHEMA}
        if set(record) - {
            "schema",
            "drafter",
            "signer",
            "decisions",
            "admission",
            "contract",
        }:
            raise AuthorshipError(
                "REPORT_AUTHORSHIP_SHAPE: unexpected authorship fields"
            )
        if "drafter" in record:
            _validate_author(
                record["drafter"],
                "drafter",
                contract=contract,
                recheck_native=recheck_native,
            )
        if "signer" not in record:
            if require_signer:
                raise AuthorshipError("REPORT_UNSIGNED_DRAFT: no recorded final signer")
            if "decisions" in record or "admission" in record:
                raise AuthorshipError(
                    "REPORT_UNSIGNED_DECISIONS: drafter cannot sign decisions"
                )
            return []
        _validate_author(
            record["signer"],
            "signer",
            contract=contract,
            recheck_native=recheck_native,
            outcomes=report_outcomes,
        )
        s = record["signer"]["launch_receipt"]
        if "drafter" in record:
            d = record["drafter"]["launch_receipt"]
            if d["no_history_run_id"] == s["no_history_run_id"]:
                raise AuthorshipError(
                    "REPORT_SIGNER_SESSION: signer needs its own launch"
                )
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
        signer_outcomes = decisions["card_outcomes"]
        if not isinstance(signer_outcomes, Mapping):
            raise AuthorshipError(
                "REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome"
            )
        from tools.report_preflight import _guard

        canonical_path = _guard()._canonical_artifact_path
        normalized_outcomes: dict[str, str] = {}
        for path, outcome in signer_outcomes.items():
            identity = canonical_path(path)
            if identity in normalized_outcomes:
                raise AuthorshipError(
                    "REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome"
                )
            normalized_outcomes[identity] = outcome
        if normalized_outcomes != card_outcomes(subject):
            raise AuthorshipError(
                "REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome"
            )
        digest = content_digest(subject)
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
    if defects:
        raise AuthorshipError("; ".join(defects))
    # Only a single-author draft passes `errors` without an authorship record.
    record = record or {"schema": SCHEMA}
    if "signer" in record:
        raise AuthorshipError("REPORT_ALREADY_SIGNED: correct an unsigned draft")
    # The contract judged here is recorded, since a consumer's history holds none.
    contract = routes.read_runtime_contract()
    _validate_author(
        author,
        "signer",
        contract=contract,
        recheck_native=True,
        require_placement=(
            isinstance(author, Mapping)
            and isinstance(author.get("resolution"), Mapping)
            and author["resolution"].get("runtime") == "claude-code"
        ),
        outcomes=card_outcomes(text),
    )
    digest = content_digest(text)
    signed_decisions = dict(decisions)
    if (
        "report_sha256" in signed_decisions
        and signed_decisions["report_sha256"] != digest
    ):
        raise AuthorshipError("REPORT_SIGNATURE_STALE: supplied report digest differs")
    signed_decisions["report_sha256"] = digest
    rendered = embed(
        text,
        {
            **record,
            "signer": author,
            "decisions": signed_decisions,
            "admission": dict(admission),
            "contract": contract_identity(contract),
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
