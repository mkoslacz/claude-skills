"""Bind delegated requests to the runtime contract and recorded operator acts.

The decision lives in an existing Markdown guide/report/decision register. JSON
launch evidence only references and fingerprints that row; it owns no decisions.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from markdown_it import MarkdownIt

from tools.launch_preconditions import (
    advisory_claude_column,
    model_at_or_above,
    resolve_judgment_route,
)


class RoutingRefusal(ValueError):
    """A launch lacks the binding required by Delegated routing authority."""


def _decision_row(guide: Path, reference: str, fields: set[str]) -> dict[str, str]:
    """Read one approved operator act from the existing Markdown authority."""
    path_text, separator, identifier = reference.partition("#")
    root = next(
        (p for p in guide.resolve().parents if (p / ".git").exists()), guide.parent
    )
    path = (root / path_text).resolve()
    if not separator or not identifier or not path.is_relative_to(root.resolve()):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: expected repository path#decision-id"
        )
    try:
        raw = path.read_bytes()
        tokens = MarkdownIt("commonmark").enable("table").parse(raw.decode())
    except (OSError, UnicodeError) as error:
        raise RoutingRefusal(f"ROUTING_OVERRIDE_INVALID: {error}") from error
    headers: list[str] = []
    cells: list[str] = []
    rows: list[dict[str, str]] = []
    header = False
    for token in tokens:
        if token.type == "table_open":
            headers = []
        elif token.type == "thead_open":
            header = True
        elif token.type == "thead_close":
            header = False
        elif token.type == "tr_open":
            cells = []
        elif token.type == "inline":
            cells.append(token.content.strip().strip("`"))
        elif token.type == "tr_close":
            if header:
                headers = cells
            elif len(headers) == len(cells) and len(set(headers)) == len(headers):
                row = dict(zip(headers, cells, strict=True))
                if row.get("Decision") == identifier:
                    rows.append(row)
    fields = fields | {"Decision", "Reason", "Operator", "Status"}
    if len(rows) != 1 or any(not rows[0].get(key) for key in fields):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: one complete structured decision row required"
        )
    row = rows[0]
    if row["Status"] != "approved":
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: operator approval required")
    return {
        **row,
        "reference": reference,
        "sha256": hashlib.sha256(json.dumps(row, sort_keys=True).encode()).hexdigest(),
    }


def decision(guide: Path, reference: str) -> dict[str, str]:
    """Read exactly one approved model/effort exception for this guide."""
    row = _decision_row(
        guide, reference, {"Guide", "Cards", "Roles", "Model", "Effort"}
    )
    root = next(
        (p for p in guide.resolve().parents if (p / ".git").exists()), guide.parent
    )
    if (root / row["Guide"]).resolve() != guide.resolve():
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_INVALID: approval or exact guide differs"
        )
    if not re.fullmatch(r"IMPL-\d+(?:,\s*IMPL-\d+)*", row["Cards"]):
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: exact card ids required")
    return row


def executor_choice_proof(
    *, guide: Path, tier: str, call: Mapping[str, Any]
) -> dict[str, str] | None:
    """Bind a cross-runtime writer to the operator's active cycle invocation.

    Invocation identity comes from dispatch input, never from the row or package.
    Legacy calls without a host declaration retain their native-runtime semantics.
    """
    from tools.round_evidence import registered_runtime

    reference = call.get("executor_choice")
    invocation = call.get("cycle_invocation")
    host = call.get("orchestrator_runtime")
    runtime = registered_runtime(call.get("runtime"))
    cross_runtime = (
        host is not None
        and registered_runtime(host).runtime_family != runtime.runtime_family
    )
    if reference is None and invocation is None and not cross_runtime:
        return None
    if not isinstance(reference, str) or not reference:
        raise RoutingRefusal(
            "EXECUTOR_CHOICE_REQUIRED: cross-runtime dispatch needs a recorded operator act"
        )
    if not isinstance(invocation, str) or not invocation.strip() or host is None:
        raise RoutingRefusal(
            "EXECUTOR_INVOCATION_REQUIRED: active invocation and orchestrator runtime required"
        )
    row = _decision_row(
        guide, reference, {"Cycle invocation", "Execution runtime", "Delegation scope"}
    )
    if row["Cycle invocation"] != invocation:
        raise RoutingRefusal(
            "EXECUTOR_INVOCATION_MISMATCH: a new cycle invocation needs a new operator act"
        )
    if registered_runtime(row["Execution runtime"]).name != runtime.name:
        raise RoutingRefusal("EXECUTOR_CHOICE_SCOPE: execution runtime differs")
    scope = row["Delegation scope"]
    if scope not in {"economy+standard", "all"} or (
        scope == "economy+standard" and tier not in {"economy", "standard"}
    ):
        raise RoutingRefusal(
            "EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope"
        )
    role = call.get("task_class", "implementation")
    if role != "implementation":
        # Even an approved act cannot export independent judgment or authoring.
        raise RoutingRefusal(
            "CAPABILITY_NOT_DELEGABLE: executor choice covers implementation only"
        )
    return {
        "reference": reference,
        "sha256": row["sha256"],
        "cycle_invocation": invocation,
        "orchestrator_runtime": str(host),
        "execution_runtime": runtime.name,
        "delegation_scope": scope,
    }


def override_proof(
    *,
    guide: Path,
    cards: Sequence[str],
    role: str,
    model: str,
    effort: str | None,
    reference: object,
) -> dict[str, str]:
    """Bind an explicitly requested exception to the operator's exact Markdown row."""
    from tools import tier_honouring as tiers

    if reference is None:
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_REQUIRED: off-route launch needs a recorded operator decision"
        )
    if not isinstance(reference, str):
        raise RoutingRefusal("ROUTING_OVERRIDE_INVALID: expected path#decision-id")
    row = decision(guide, reference)
    selected = {tiers.normalise_card(c.strip()) for c in row["Cards"].split(",")}
    guide_cards = {c for a in tiers.read_plan(guide.read_text()) for c in a.cards}
    if (
        not set(cards) <= selected <= guide_cards
        or role not in [r.strip() for r in row["Roles"].split(",")]
        or (row["Model"], row["Effort"]) != (model, effort or "none")
    ):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_SCOPE: cards, role or requested pair differs"
        )
    return {"reference": reference, "sha256": row["sha256"]}


def validate_request(
    *,
    guide: Path,
    cards: Sequence[str],
    tier: str,
    profile: str,
    model: str,
    effort: str | None,
    call: Mapping[str, Any],
    contract: str,
) -> dict[str, Any]:
    """Validate a Claude request against the one table, floor and failure ladder."""
    from tools import tier_honouring as tiers

    role = call.get("task_class", "implementation")
    protected = role in {
        "independent verification",
        "outcome measurement",
        "semantic review",
    }
    if role != "implementation" and not protected:
        raise RoutingRefusal(f"ROUTING_ROLE_INVALID: unsupported card role {role!r}")
    column = advisory_claude_column(contract)
    route_tier, route_profile = (
        resolve_judgment_route(
            "claude-code",
            "standard" if tier == "economy" else tier,
            "promoted" if tier == "economy" else profile,
            contract,
        )
        if protected
        else (tier, profile)
    )
    position = tiers.PROFILE_WORDS.index(route_profile)
    arms = column[route_tier][position]

    def matches(
        arm: Any, selected_model: str = model, selected_effort: str | None = effort
    ) -> bool:
        return (
            arm is not None
            and model_at_or_above(selected_model, arm.model)
            and (
                selected_effort in arm.efforts
                if selected_effort is not None
                else not arm.efforts
            )
        )

    placed = [
        (tiers.TIER_WORDS.index(name), p)
        for name, rungs in column.items()
        for p, alternatives in enumerate(rungs)
        if any(matches(arm) for arm in alternatives)
    ]
    floor = (tiers.TIER_WORDS.index(route_tier), position)
    if protected and (not placed or max(placed) < floor):
        raise RoutingRefusal(
            f"ROUTING_VERIFICATION_FLOOR: {role} requires {route_tier}/{route_profile}"
        )
    proof: dict[str, Any] = {
        "requested_model": model,
        "requested_effort": effort,
        "task_class": role,
    }
    override = call.get("routing_override")
    if override is not None:
        proof["routing_override"] = override_proof(
            guide=guide,
            cards=cards,
            role=role,
            model=model,
            effort=effort,
            reference=override,
        )
        return proof
    reason = call.get("resolution_reason", "")
    if isinstance(reason, str) and reason.startswith(tiers.OPERATOR_PAIR_REASON):
        raise RoutingRefusal(
            "ROUTING_OVERRIDE_REQUIRED: an operator-pair reason is not a decision"
        )
    retry = call.get("routing_retry")
    if retry is not None:
        if (
            not isinstance(retry, Mapping)
            or not retry.get("reason")
            or not retry.get("record")
        ):
            raise RoutingRefusal(
                "ROUTING_RETRY_INVALID: failed record and reason required"
            )
        previous = tiers.read_record(Path(retry["record"]), str(call["runtime"]))
        if (
            previous.model is None
            or not any(matches(arm, previous.model, previous.effort) for arm in arms)
            or set(previous.cards) != set(cards)
        ):
            raise RoutingRefusal(
                "ROUTING_RETRY_INVALID: prior launch is not this card's starting rung"
            )
        rungs = column[route_tier]
        if position + 1 < len(rungs):
            arms = rungs[position + 1][:1]
        elif route_tier != "high":
            next_tier = tiers.TIER_WORDS[tiers.TIER_WORDS.index(route_tier) + 1]
            arms = column[next_tier][0][:1]
        else:
            arms = tuple(
                arm
                for arm in arms[1:2]
                if not matches(arm, previous.model, previous.effort)
            )
        proof["routing_retry"] = dict(retry)
    elif (
        isinstance(reason, str)
        and reason.startswith("within-row alternative: ")
        and reason.partition(":")[2].strip()
    ):
        arms = arms[1:2]
    else:
        arms = arms[:1]
    if not any(matches(arm) for arm in arms):
        raise RoutingRefusal(
            f"ROUTING_RUNG_MISMATCH: {role} {tier}/{profile} does not route to {model}/{effort}; "
            "session pins and artifact prose grant no override"
        )
    return proof
