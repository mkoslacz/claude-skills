"""Antigravity (`agy`) model mapping and the protected-step launch route.

The mapping is Mateusz's operator decision of 2026-12-02 (source report
`operator-findings-20261202-1549-antigravity-runtime.md`, OP-01): "wszystko na
opus na neon, fable na carbon, haiku na hydrogen, sonnet na neon, zachowujemy
takie same efforty (chyba ze nie mapuje sie 1:1 to dobierz)", amended the same
day: Sonnet takes Neon one effort level below the level Opus would take, with a
floor of `low`, and under agy only Google models are resolved, never the
`claude-*` IDs agy also lists. It is code-owned
data, never prose in `references/runtime-execution.md`, so a tier resolved for
a Claude family reaches agy through exactly one reader.

An effort keeps its name where the agy line offers it; otherwise it takes the
strongest offered level at or below it. A family's step-down then lowers that
level within the line's offered levels, never below the lowest. agy carries the effort inside the model
ID (`gemini-4-neon-high`), so the resolved ID is the whole launch value. A live
`agy models` listing (`<id>\\t<label>` rows) is the availability check: an ID it
does not list is refused by line and effort, never replaced by a neighbour.

Every protected step launches through the swarm plan below and is admitted
through the `antigravity` record adapter: the writer wave and report signing,
and the verifier, the outcome owner and the terminal owner, which take the
judgment floor through `judgment_launch`.

The launch route is code-owned here too: `render_plan` writes one
`agy-swarm-launch-plan-v1` per protected role, the agy coordinator executes its
`swarm add` calls, `collect_heads` carries each `share` writer's work into its
provisioned worktree before `kill`, and `retain` writes one
`agy-swarm-collection-v1` per member after it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ANTIGRAVITY_RUNTIME = "antigravity"
ID_PREFIX = "gemini-4"
EFFORT_ORDER = ("low", "medium", "high", "xhigh", "max")
FAMILY_LINES = {
    "opus": "neon",
    "sonnet": "neon",
    "fable": "carbon",
    "haiku": "hydrogen",
}
#: Levels a family steps down from the 1:1 level, within its line (amendment 1).
FAMILY_STEP_DOWN = {"sonnet": 1}
LINE_EFFORTS = {
    "neon": ("low", "medium", "high", "xhigh"),
    "carbon": ("low", "medium", "high"),
    "hydrogen": ("low", "medium", "high", "xhigh"),
}
PLAN_SCHEMA = "agy-swarm-launch-plan-v1"
COLLECTION_SCHEMA = "agy-swarm-collection-v1"
PLAN_ROLES = ("writer", "signer", "verifier", "outcome-owner", "terminal-owner")
#: Roles whose model is `judgment_model`, never the pair their caller resolved.
JUDGMENT_ROLES = ("verifier", "outcome-owner", "terminal-owner")
JUDGMENT_PAIR = ("opus", "max")
#: The coordinator's launch tool, as a launch call and its inventory name it.
LAUNCH_TOOL = "swarm.add"
LAUNCH_COMMAND = 'swarm{action:"add", name, brief, model, workspace}'
DEFAULT_RECORDS_ROOT = "~/.gemini/antigravity-cli"
TERMINAL_PROTOCOL = (
    "When you finish, post `@coordinator [done] <your return>` or "
    "`@coordinator [blocked] <exact reason>` exactly once, then wait."
)
OPERATOR_MODEL_EXCEPTION = "The operator asked for this model."
#: The `conversation_summaries` columns `retain` exports; never the database.
SUMMARY_COLUMNS = (
    "conversation_id",
    "step_count",
    "status",
    "agent_name",
    "parent_conversation_id",
    "nesting_depth",
    "killed",
    "workspace_uris",
    "last_modified_time",
)
_FULL_SHA = re.compile(r"[0-9a-f]{40}")
#: agy's own `swarm add` name rule, as its refusal states it; a name outside it
#: is refused by agy at launch, so it is refused here before a plan is written.
MEMBER_NAME_RULE = "lowercase letters, digits, - or _, starting with a letter or digit"
MEMBER_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
_CONVERSATION_ID = re.compile(r"[0-9a-f][0-9a-f-]{7,63}")


class AgyModelRefusal(ValueError):
    """A named refusal at the Antigravity model boundary."""


def family(model: str) -> str:
    """The Claude family a model ID or bare family token names."""

    from tools.launch_preconditions import claude_model

    token = model.strip().lower()
    identity = claude_model(token)
    name = identity.family if identity is not None else token
    if name not in FAMILY_LINES:
        raise AgyModelRefusal(
            f"AGY_FAMILY_UNMAPPED: {model!r} names no mapped Claude family; "
            f"mapped: {', '.join(FAMILY_LINES)}"
        )
    return name


def line_effort(line: str, effort: str) -> str:
    """The effort *line* offers for *effort*: the same, else the strongest below."""

    if effort not in EFFORT_ORDER:
        raise AgyModelRefusal(
            f"AGY_EFFORT_UNKNOWN: {effort!r} is not a Claude effort; "
            f"known: {', '.join(EFFORT_ORDER)}"
        )
    offered = LINE_EFFORTS[line]
    rank = EFFORT_ORDER.index(effort)
    below = [level for level in offered if EFFORT_ORDER.index(level) <= rank]
    if not below:
        raise AgyModelRefusal(
            f"AGY_EFFORT_UNOFFERED: agy line {line!r} offers no effort at or "
            f"below {effort!r}"
        )
    return below[-1]


def live_ids(listing: str) -> frozenset[str]:
    """Model IDs of an `agy models` listing: the first field of each tab row."""

    return frozenset(
        row.split("\t", 1)[0].strip()
        for row in listing.splitlines()
        if "\t" in row and row.split("\t", 1)[0].strip()
    )


def resolve(model: str, effort: str, listing: str | None = None) -> str:
    """The agy model ID a Claude model (or family) and effort launch as."""

    name = family(model)
    line = FAMILY_LINES[name]
    level = line_effort(line, effort)
    offered = LINE_EFFORTS[line]
    level = offered[max(0, offered.index(level) - FAMILY_STEP_DOWN.get(name, 0))]
    agy_id = f"{ID_PREFIX}-{line}-{level}"
    if listing is not None and agy_id not in live_ids(listing):
        raise AgyModelRefusal(
            f"AGY_MODEL_ABSENT: line {line!r} at effort {level!r} ({agy_id}) is "
            "not in the live `agy models` listing"
        )
    return agy_id


def table() -> list[tuple[str, str, str]]:
    """Every (family, Claude effort, agy ID) row of the operator mapping."""

    return [
        (name, effort, resolve(name, effort))
        for name in FAMILY_LINES
        for effort in EFFORT_ORDER
    ]


# --- the swarm launch plan ---------------------------------------------------------


def listing_text(path: Path) -> str:
    """A saved `agy models` listing's text; a JSON (Codex) catalogue refuses by name."""

    text = path.read_text(encoding="utf-8")
    try:
        json.loads(text)
    except ValueError:
        return text
    raise AgyModelRefusal(
        f"AGY_LISTING_NOT_AGY: {path} is a JSON catalogue, not an `agy models` listing"
    )


def judgment_model(listing: str, requested: str | None = None) -> str:
    """The one agy model the verifier, outcome owner and terminal owner run on.

    It is the `antigravity` judgment ladder at today's floor. An unlisted floor ID
    refuses by line and effort (G-440-Q3); a *requested* model the ladder does not
    offer refuses naming the floor (G-440-Q4).
    """

    from tools.launch_preconditions import (
        RUNTIME_EXECUTION_CONTRACT,
        judgment_pairs_at_or_above,
        resolve_judgment_route,
    )

    contract = RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8")
    floor = resolve_judgment_route(ANTIGRAVITY_RUNTIME, "standard", "default", contract)
    pairs = judgment_pairs_at_or_above(
        ANTIGRAVITY_RUNTIME, floor, contract, catalogue=listing
    )
    if not pairs:
        resolve(*JUDGMENT_PAIR, listing)  # refuses AGY_MODEL_ABSENT, naming the ID
        raise AgyModelRefusal(f"AGY_JUDGMENT_FLOOR: none at {floor[0]}/{floor[1]}")
    offered = [model for model, _ in pairs]
    if requested is not None and requested not in offered:
        raise AgyModelRefusal(
            f"AGY_JUDGMENT_FLOOR: {requested} is below the judgment floor "
            f"{floor[0]}/{floor[1]}; it admits only {', '.join(offered)}"
        )
    return offered[0]


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def add_brief(path: str, digest: str) -> str:
    """The exact board brief: the code-owned brief instruction plus two sentences."""

    from tools.wave_driver import brief_instruction

    return " ".join(
        (
            brief_instruction(path, digest, native=True),
            TERMINAL_PROTOCOL,
            OPERATOR_MODEL_EXCEPTION,
        )
    )


def add_call(name: str, brief: str, model: str, workspace: str) -> str:
    """The exact `swarm{action:"add", name, brief, model, workspace}` text."""

    values = {"name": name, "brief": brief, "model": model, "workspace": workspace}
    fields = ", ".join(key + ":" + json.dumps(value) for key, value in values.items())
    return 'swarm{action:"add", ' + fields + "}"


def _plan_refusal(code: str, role: str, detail: str) -> AgyModelRefusal:
    return AgyModelRefusal(f"{code}: role {role!r}: {detail}")


def _member_refusal(role: str, name: str, code: str, detail: str) -> AgyModelRefusal:
    return AgyModelRefusal(f"{code}: role {role!r} member {name!r}: {detail}")


def render_plan(
    role: str,
    run: str,
    base: str,
    listing: str,
    members: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """One `agy-swarm-launch-plan-v1` for *role* from the members its caller hands it.

    Each member carries `name`, `claude` {`model`, `effort`}, `tier`, `brief`
    {`path`, `sha256`} and `workspace`. A writer's or signer's model is its Claude
    pair through `resolve`; a judgment role's is `judgment_model`, whatever pair it
    arrives with, and an optional member `model` below that floor refuses. A
    signer outside the single-author class names that floor as its `model` and
    takes it, keeping its Claude pair as resolved. Every model is checked against
    *listing* before anything returns.
    """

    if role not in PLAN_ROLES:
        raise _plan_refusal("AGY_PLAN_ROLE", role, f"known: {', '.join(PLAN_ROLES)}")
    if not _FULL_SHA.fullmatch(base):
        raise _plan_refusal("AGY_PLAN_BASE", role, f"{base!r} is not a full SHA")
    if not members:
        raise _plan_refusal(
            "AGY_PLAN_EMPTY", role, "no members; an empty swarm launches nothing"
        )
    if role != "writer" and len(members) != 1:
        raise _plan_refusal(
            "AGY_PLAN_MEMBERS", role, f"takes exactly one member, not {len(members)}"
        )
    workspace = "share" if role == "writer" else "inherit"
    planned: list[dict[str, Any]] = []
    for member in members:
        name = member.get("name")
        if not isinstance(name, str) or not MEMBER_NAME.fullmatch(name):
            raise _plan_refusal(
                "AGY_PLAN_MEMBER",
                role,
                f"name {name!r} is not an agy swarm member name ({MEMBER_NAME_RULE})",
            )
        if any(entry["name"] == name for entry in planned):
            raise _plan_refusal("AGY_PLAN_MEMBER", role, f"duplicate member {name!r}")
        if member.get("workspace") != workspace:
            raise _plan_refusal(
                "AGY_PLAN_WORKSPACE",
                role,
                f"member {name!r} declares workspace {member.get('workspace')!r}; "
                f"the role takes {workspace!r}",
            )
        brief = member.get("brief")
        path = brief.get("path") if isinstance(brief, Mapping) else None
        digest = brief.get("sha256") if isinstance(brief, Mapping) else None
        if not isinstance(path, str) or not isinstance(digest, str):
            raise _plan_refusal(
                "AGY_PLAN_BRIEF", role, f"member {name!r} has no brief path and SHA-256"
            )
        try:
            actual = _sha256(Path(path).read_bytes())
        except OSError as error:
            raise _plan_refusal(
                "AGY_PLAN_BRIEF", role, f"member {name!r} brief unreadable: {error}"
            ) from error
        if actual != digest:
            raise _plan_refusal(
                "AGY_PLAN_BRIEF",
                role,
                f"member {name!r} brief {path} has SHA-256 {actual}, not {digest}",
            )
        tier = member.get("tier")
        if not isinstance(tier, str) or not tier:
            raise _plan_refusal("AGY_PLAN_MEMBER", role, f"member {name!r} has no tier")
        pair = member.get("claude")
        claude_model = pair.get("model") if isinstance(pair, Mapping) else None
        effort = pair.get("effort") if isinstance(pair, Mapping) else None
        if role in JUDGMENT_ROLES:
            claude_model, effort = JUDGMENT_PAIR
            model = judgment_model(listing, member.get("model"))
        elif role == "signer" and member.get("model") is not None:
            model = judgment_model(listing, member.get("model"))
        elif isinstance(claude_model, str) and isinstance(effort, str):
            model = resolve(claude_model, effort, listing)
        else:
            raise _plan_refusal(
                "AGY_PLAN_MEMBER", role, f"member {name!r} has no Claude pair"
            )
        text = add_brief(path, digest)
        planned.append(
            {
                "name": name,
                "model": model,
                "workspace": workspace,
                "brief": {"path": path, "sha256": digest},
                "add_brief": text,
                "add_brief_sha256": _sha256(text.encode("utf-8")),
                "claude": {"model": claude_model, "effort": effort},
                "tier": tier,
                "call": add_call(name, text, model, workspace),
            }
        )
    return {
        "schema": PLAN_SCHEMA,
        "role": role,
        "run": run,
        "base": base,
        "listing_sha256": _sha256(listing.encode("utf-8")),
        "members": planned,
    }


def judgment_launch(
    role: str, run: str, base: str, listing: str, brief: Path, tier: str, plan: Path
) -> dict[str, Any]:
    """Write the one-member plan of judgment *role* briefed by *brief*; return its call fields.

    The member is named after its role, takes `inherit` and the judgment floor,
    and is briefed by *brief*'s path and SHA-256. The returned `swarm` and
    `launcher` fields bind a protected call to the plan's bytes and its member.
    """

    if role not in JUDGMENT_ROLES:
        raise _plan_refusal(
            "AGY_PLAN_ROLE", role, f"judgment roles: {', '.join(JUDGMENT_ROLES)}"
        )
    member = {
        "name": role,
        "claude": dict(zip(("model", "effort"), JUDGMENT_PAIR, strict=True)),
        "tier": tier,
        "brief": {"path": str(brief), "sha256": _sha256(brief.read_bytes())},
        "workspace": "inherit",
    }
    text = json.dumps(render_plan(role, run, base, listing, [member]), indent=2) + "\n"
    plan.write_text(text, encoding="utf-8")
    planned = json.loads(text)["members"][0]
    return {
        "swarm": {
            "plan": str(plan),
            "plan_sha256": _sha256(text.encode("utf-8")),
            "member": role,
            "model": planned["model"],
            "effort": planned["model"].rsplit("-", 1)[1],
            "add_brief": planned["add_brief"],
            "add_brief_sha256": planned["add_brief_sha256"],
        },
        "launcher": {"tool": LAUNCH_TOOL, "plan": str(plan), "member": role},
    }


def load_plan(path: Path) -> tuple[dict[str, Any], str]:
    """A rendered plan and the SHA-256 of its bytes."""

    data = path.read_bytes()
    try:
        plan = json.loads(data)
    except ValueError as error:
        raise AgyModelRefusal(f"AGY_PLAN_SCHEMA: {path} is not JSON") from error
    if not isinstance(plan, dict) or plan.get("schema") != PLAN_SCHEMA:
        raise AgyModelRefusal(f"AGY_PLAN_SCHEMA: {path} is not a {PLAN_SCHEMA}")
    return plan, _sha256(data)


# --- the coordinator's own records ---------------------------------------------------


def _system_dir(records_root: Path, conversation: str) -> Path:
    if not _CONVERSATION_ID.fullmatch(conversation):
        raise AgyModelRefusal(
            f"AGY_RECORDS: {conversation!r} is not an agy conversation ID"
        )
    return records_root / "brain" / conversation / ".system_generated"


def _json_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise AgyModelRefusal(f"AGY_RECORDS: {path} is not JSON") from error
    if not isinstance(value, dict):
        raise AgyModelRefusal(f"AGY_RECORDS: {path} is not a JSON object")
    return value


def _members_state(path: Path) -> dict[str, Any]:
    members = _json_object(path).get("members")
    if not isinstance(members, dict):
        raise AgyModelRefusal(f"AGY_RECORDS: {path} has no members object")
    return members


def _result_json(content: object) -> dict[str, Any] | None:
    """A tool result row's JSON line: agy prefixes it with timing lines."""

    for line in str(content).splitlines():
        if line.startswith("{"):
            try:
                value = json.loads(line)
            except ValueError:
                return None
            return value if isinstance(value, dict) else None
    return None


def _swarm_adds(transcript: Path) -> list[dict[str, Any]]:
    """Each `swarm add` call's arguments and result, in transcript order.

    A `PLANNER_RESPONSE` row's `tool_calls` are answered, in order, by the
    `GENERIC` rows that follow it.
    """

    adds: list[dict[str, Any]] = []
    pending: list[dict[str, Any] | None] = []
    for number, line in enumerate(transcript.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError as error:
            raise AgyModelRefusal(
                f"AGY_RECORDS: {transcript} row {number} is not JSON"
            ) from error
        kind = row.get("type") if isinstance(row, dict) else None
        if kind == "PLANNER_RESPONSE":
            pending = []
            for call in row.get("tool_calls") or []:
                arguments = call.get("args") if isinstance(call, dict) else None
                entry = None
                if (
                    isinstance(arguments, dict)
                    and call.get("name") == "swarm"
                    and arguments.get("action") == "add"
                ):
                    entry = {"args": arguments, "result": None}
                    adds.append(entry)
                pending.append(entry)
        elif kind == "GENERIC" and pending:
            answered = pending.pop(0)
            if answered is not None:
                answered["result"] = _result_json(row.get("content"))
    return adds


def check_adds(
    plan: Mapping[str, Any], transcript: Path, members_json: Path
) -> dict[str, str]:
    """Each planned member's conversation ID, once its `add` matches the plan.

    Any disagreement refuses the plan's role, naming the member.
    """

    role = plan["role"]
    adds = _swarm_adds(transcript)
    state = _members_state(members_json)
    conversations: dict[str, str] = {}
    for member in plan["members"]:
        name = member["name"]

        calls = [entry for entry in adds if entry["args"].get("name") == name]
        if not calls:
            raise _member_refusal(
                role,
                name,
                "AGY_ADD_MISSING",
                "no `swarm add` call in the coordinator transcript",
            )
        if len(calls) > 1:
            raise _member_refusal(
                role, name, "AGY_ADD_DUPLICATE", f"{len(calls)} `swarm add` calls"
            )
        arguments, result = calls[0]["args"], calls[0]["result"]
        for field, planned in (
            ("name", name),
            ("model", member["model"]),
            ("workspace", member["workspace"]),
            ("brief", member["add_brief"]),
        ):
            if arguments.get(field) != planned:
                raise _member_refusal(
                    role,
                    name,
                    "AGY_ADD_CALL",
                    f"call {field} {arguments.get(field)!r} differs from the plan's "
                    f"{planned!r}",
                )
        if result is None or result.get("status") != "added":
            status = None if result is None else result.get("status")
            raise _member_refusal(
                role, name, "AGY_ADD_RESULT", f"result status {status!r} is not 'added'"
            )
        if result.get("model") != member["model"]:
            raise _member_refusal(
                role,
                name,
                "AGY_ADD_RESULT",
                f"result model {result.get('model')!r} differs from the plan's "
                f"{member['model']!r}",
            )
        conversation = result.get("conversation_id")
        if not isinstance(conversation, str) or not conversation:
            raise _member_refusal(
                role,
                name,
                "AGY_ADD_CONVERSATION",
                "the result carries no conversation_id",
            )
        entry = state.get(name)
        recorded = entry if isinstance(entry, dict) else {}
        for field, planned in (
            ("applied_model", member["model"]),
            ("workspace_mode", member["workspace"]),
        ):
            if recorded.get(field) != planned:
                raise _member_refusal(
                    role,
                    name,
                    "AGY_ADD_MEMBERS",
                    f"members.json {field} {recorded.get(field)!r} differs from the "
                    f"plan's {planned!r}",
                )
        conversations[name] = conversation
    return conversations


# --- collection before `kill`, retention after it ----------------------------------


def _git(cwd: Path, *arguments: str, env: Mapping[str, str] | None = None) -> str:
    result = subprocess.run(
        ["git", *arguments],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise AgyModelRefusal(
            f"AGY_GIT: git {arguments[0]} in {cwd} refused: {result.stderr.strip()}"
        )
    return result.stdout.strip()


def _common_dir(path: Path) -> Path | None:
    """The Git common directory *path* belongs to, or None outside a repository."""

    if not path.is_dir():
        return None
    try:
        common = _git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")
    except AgyModelRefusal:
        return None
    return Path(common).resolve()


def worktree_tree(path: Path) -> str:
    """The tree hash of *path*'s working files, tracked and untracked, index untouched."""

    with tempfile.TemporaryDirectory() as scratch:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(scratch) / "index"))
        _git(path, "read-tree", "HEAD", env=env)
        _git(path, "add", "--all", env=env)
        return _git(path, "write-tree", env=env)


def collect_heads(
    plan_path: Path,
    *,
    repo: Path,
    records_root: Path,
    coordinator: str,
    worktrees: Mapping[str, Path],
) -> dict[str, Any]:
    """Carry each `share` writer's work into its provisioned worktree, before `kill`.

    Uncommitted work is carried byte for byte and left uncommitted; a commit on
    the member's swarm branch moves the provisioned worktree, detached, to it, so
    that worktree's own HEAD keeps the commit reachable once agy deletes the
    branch. Every member is checked before any worktree changes.
    """

    plan, plan_sha = load_plan(plan_path)
    role, base = plan["role"], plan["base"]
    if role != "writer":
        raise _plan_refusal(
            "AGY_COLLECT_ROLE", role, "only `share` writers are collected"
        )
    system = _system_dir(records_root, coordinator)
    members_json = system / "swarm" / "members.json"
    check_adds(plan, system / "logs" / "transcript_full.jsonl", members_json)
    state = _members_state(members_json)
    common = _common_dir(repo)
    checked: list[tuple[str, Path, Path, str, bool]] = []
    for member in plan["members"]:
        name = member["name"]

        entry = state[name]
        if entry.get("phase") == "KILLED" or entry.get("killed") is True:
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_KILLED",
                "already KILLED; its `share` worktree and branch are gone",
            )
        share = Path(str(entry.get("workspace")))
        if common is None or _common_dir(share) != common:
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_FOREIGN",
                f"{share} is not a worktree of {repo}; its commit would not be in "
                "this object store",
            )
        target = worktrees.get(name)
        if (
            target is None
            or _common_dir(target) != common
            or _git(target, "rev-parse", "HEAD") != base
        ):
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_PROVISIONED",
                f"no provisioned worktree at {base} ({target})",
            )
        if _git(target, "status", "--porcelain", "--untracked-files=all"):
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_PROVISIONED",
                f"provisioned worktree {target} has changes; a `share` writer works "
                f"only in the worktree agy gave it ({share}), which collect-heads "
                "carries in",
            )
        head = _git(share, "rev-parse", "HEAD")
        descends = subprocess.run(
            ["git", "merge-base", "--is-ancestor", base, head],
            cwd=share,
            capture_output=True,
            check=False,
        )
        if descends.returncode:
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_NOT_DESCENDANT",
                f"head {head} does not descend from {base}",
            )
        changed = bool(_git(share, "status", "--porcelain", "--untracked-files=all"))
        if head != base and changed:
            raise _member_refusal(
                role,
                name,
                "AGY_COLLECT_COMMIT_AND_CHANGES",
                f"head {head} is a commit and the worktree also has uncommitted changes",
            )
        checked.append((name, share, target, head, changed))
    heads: dict[str, Any] = {}
    for name, share, target, head, changed in checked:
        tree = worktree_tree(share)
        if head != base:
            _git(target, "checkout", "--quiet", "--detach", head)
        elif changed:
            _git(target, "read-tree", "-m", "-u", "HEAD", tree)
            _git(target, "reset", "--quiet")
        heads[name] = {
            "workspace": str(share),
            "provisioned": str(target),
            "head": _git(target, "rev-parse", "HEAD"),
            "tree": worktree_tree(target),
        }
        if heads[name]["tree"] != tree:
            raise AgyModelRefusal(
                f"AGY_COLLECT_TREE: role {role!r} member {name!r}: collected tree "
                f"{heads[name]['tree']} differs from the `share` tree {tree}"
            )
    return {
        "plan": {"path": str(plan_path.resolve()), "sha256": plan_sha},
        "base": base,
        "heads": heads,
    }


def _summary_rows(database: Path, conversations: Sequence[str]) -> list[dict[str, Any]]:
    """The named `conversation_summaries` rows, read through a read-only connection."""

    query = (
        f"SELECT {', '.join(SUMMARY_COLUMNS)} FROM conversation_summaries "
        f"WHERE conversation_id IN ({', '.join('?' for _ in conversations)}) "
        "ORDER BY conversation_id"
    )
    try:
        connection = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            rows = connection.execute(query, tuple(conversations)).fetchall()
        finally:
            connection.close()
    except sqlite3.Error as error:
        raise AgyModelRefusal(
            f"AGY_RETAIN_SUMMARIES: {database} unreadable: {error}"
        ) from error
    return [dict(zip(SUMMARY_COLUMNS, row, strict=True)) for row in rows]


def _agy_version() -> str:
    try:
        result = subprocess.run(
            ["agy", "--version"], capture_output=True, text=True, check=False
        )
    except OSError as error:
        raise AgyModelRefusal(f"AGY_VERSION_UNAVAILABLE: {error}") from error
    if result.returncode or not result.stdout.strip():
        raise AgyModelRefusal(
            f"AGY_VERSION_UNAVAILABLE: `agy --version` exited {result.returncode}"
        )
    return result.stdout.strip()


def retain(
    plan_path: Path,
    *,
    records_root: Path,
    coordinator: str,
    records_dir: Path,
    heads_path: Path | None,
    agy_version: str,
) -> list[Path]:
    """Copy, hash and record each member's agy records after `kill`.

    Writes `<records_dir>/<member>/collection.json` beside the retained copies.
    A member already retained keeps its first record: its digests are final.
    """

    plan, plan_sha = load_plan(plan_path)
    role = plan["role"]
    system = _system_dir(records_root, coordinator)
    members_json = system / "swarm" / "members.json"
    conversations = check_adds(
        plan, system / "logs" / "transcript_full.jsonl", members_json
    )
    state = _members_state(members_json)
    heads: Mapping[str, Any] = {}
    if heads_path is not None:
        collected = _json_object(heads_path)
        if collected.get("plan", {}).get("sha256") != plan_sha:
            raise _plan_refusal(
                "AGY_RETAIN_HEADS", role, f"{heads_path} was collected for another plan"
            )
        heads = collected.get("heads") or {}
    database = records_root / "conversation_summaries.db"
    pending: list[tuple[Mapping[str, Any], list[Path], list[dict[str, Any]]]] = []
    for member in plan["members"]:
        name = member["name"]
        conversation = conversations[name]
        phase = state[name].get("phase")
        if phase != "KILLED":
            raise _member_refusal(
                role,
                name,
                "AGY_RETAIN_NOT_KILLED",
                f"phase {phase!r}; retain runs after kill",
            )
        if member["workspace"] == "share" and name not in heads:
            raise _member_refusal(
                role,
                name,
                "AGY_RETAIN_UNCOLLECTED",
                "its heads were not collected before kill",
            )
        own = _system_dir(records_root, conversation)
        sources = [
            system / "swarm" / "members.json",
            system / "swarm" / "board.jsonl",
            system / "swarm" / "swarm.json",
            system / "subagents" / (conversation + ".json"),
            system / "logs" / "transcript_full.jsonl",
            own / "logs" / "transcript_full.jsonl",
            records_root / "conversations" / (conversation + ".db"),
        ]
        missing = [str(source) for source in sources if not source.is_file()]
        if missing:
            raise _member_refusal(role, name, "AGY_RETAIN_MISSING", ", ".join(missing))
        rows = _summary_rows(database, sorted({conversation, coordinator}))
        if len(rows) != 2:
            raise _member_refusal(
                role,
                name,
                "AGY_RETAIN_SUMMARIES",
                f"{len(rows)} conversation_summaries "
                "rows for the member and its coordinator, not 2",
            )
        pending.append((member, sources, rows))
    written: list[Path] = []
    for member, sources, rows in pending:
        name = member["name"]
        destination = records_dir / name
        record_path = destination / "collection.json"
        written.append(record_path)
        if record_path.exists():
            continue
        retained_root = destination / "retained"
        retained: dict[str, str] = {}
        for source in sources:
            relative = source.relative_to(records_root).as_posix()
            copy = retained_root / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, copy)
            retained[relative] = _sha256(copy.read_bytes())
        export = retained_root / "conversation_summaries-rows.json"
        export.write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
        retained[export.name] = _sha256(export.read_bytes())
        entry = state[name]
        collected_head = heads.get(name)
        record = {
            "schema": COLLECTION_SCHEMA,
            "agy_version": agy_version,
            "plan": {"path": str(plan_path.resolve()), "sha256": plan_sha},
            "coordinator": coordinator,
            "member": {
                "name": name,
                "conversation_id": conversations[name],
                "workspace_mode": entry["workspace_mode"],
                "applied_model": entry["applied_model"],
                "add_brief_sha256": member["add_brief_sha256"],
            },
            "head": (
                {"tree": collected_head["tree"], "head": collected_head["head"]}
                if collected_head is not None and member["workspace"] == "share"
                else None
            ),
            "retained_root": str(retained_root.resolve()),
            "retained": dict(sorted(retained.items())),
        }
        record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return written


def _worktree_argument(value: str) -> tuple[str, Path]:
    name, separator, path = value.partition("=")
    if not separator or not name or not path:
        raise argparse.ArgumentTypeError(f"expected NAME=PATH, not {value!r}")
    return name, Path(path)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    resolving = commands.add_parser("resolve", help="print one agy model ID")
    resolving.add_argument("--model", required=True, help="Claude model ID or family")
    resolving.add_argument("--effort", required=True)
    resolving.add_argument(
        "--models-file", type=Path, help="saved `agy models` output to check against"
    )
    commands.add_parser("table", help="print the full operator mapping")
    planning = commands.add_parser("plan", help=f"write one {PLAN_SCHEMA}")
    planning.add_argument("--role", required=True, choices=PLAN_ROLES)
    planning.add_argument("--run", required=True)
    planning.add_argument("--base", required=True, help="full launch base SHA")
    planning.add_argument("--models-file", type=Path, required=True)
    planning.add_argument(
        "--members", type=Path, required=True, help="JSON list of the role's members"
    )
    planning.add_argument("--out", type=Path, required=True)
    collecting = commands.add_parser(
        "collect-heads", help="carry each `share` writer's work in, before kill"
    )
    retaining = commands.add_parser(
        "retain", help=f"write one {COLLECTION_SCHEMA} per member, after kill"
    )
    for command in (collecting, retaining):
        command.add_argument("--plan", type=Path, required=True)
        command.add_argument("--coordinator", required=True, help="conversation ID")
        command.add_argument(
            "--records-root", type=Path, default=Path(DEFAULT_RECORDS_ROOT)
        )
    collecting.add_argument("--repo", type=Path, required=True)
    collecting.add_argument(
        "--worktree",
        type=_worktree_argument,
        action="append",
        default=[],
        help="NAME=PATH of a member's provisioned worktree",
    )
    collecting.add_argument("--out", type=Path, required=True)
    retaining.add_argument("--records-dir", type=Path, required=True)
    retaining.add_argument("--heads", type=Path, help="collect-heads output")
    args = parser.parse_args(argv)
    try:
        if args.command == "table":
            print("family\teffort\tagy model")
            for name, effort, agy_id in table():
                print(f"{name}\t{effort}\t{agy_id}")
            return 0
        if args.command == "plan":
            members = json.loads(args.members.read_text(encoding="utf-8"))
            if not isinstance(members, list):
                raise AgyModelRefusal(f"AGY_PLAN_MEMBER: {args.members} is not a list")
            plan = render_plan(
                args.role,
                args.run,
                args.base,
                args.models_file.read_text(encoding="utf-8"),
                members,
            )
            args.out.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
            print(args.out)
            return 0
        if args.command == "collect-heads":
            collected = collect_heads(
                args.plan,
                repo=args.repo,
                records_root=args.records_root.expanduser(),
                coordinator=args.coordinator,
                worktrees=dict(args.worktree),
            )
            args.out.write_text(
                json.dumps(collected, indent=2) + "\n", encoding="utf-8"
            )
            print(args.out)
            return 0
        if args.command == "retain":
            for record in retain(
                args.plan,
                records_root=args.records_root.expanduser(),
                coordinator=args.coordinator,
                records_dir=args.records_dir,
                heads_path=args.heads,
                agy_version=_agy_version(),
            ):
                print(record)
            return 0
        listing = (
            args.models_file.read_text(encoding="utf-8")
            if args.models_file is not None
            else None
        )
        print(resolve(args.model, args.effort, listing))
        return 0
    except (AgyModelRefusal, OSError) as error:
        print(f"agy models: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
