#!/usr/bin/env python3
"""Generate ephemeral round inputs from the guide, launch calls, native returns and Git.

``declare`` writes tier-resolution-v1 before dispatch; its input is the launcher's
actual call arguments, never a retrospective implementation report. ``capture``
snapshots one returned writer's output, including uncommitted bytes. ``collect``
resolves those bytes to the commit that delivered them, checks guide ownership,
and emits the existing manifest, terminal records and canonical receipts. Capture
the integrator separately, from its verbatim writer commit before amendments. Nothing here
commits, launches an agent, changes a gate verdict or maintains lifecycle state.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from collections import OrderedDict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path, PurePosixPath
from types import ModuleType
from typing import Any, NamedTuple

from markdown_it import MarkdownIt

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import attempt_identity, host_gate_lock, worker_terminal_record
from tools import tier_honouring as tier
from tools.launch_preconditions import (
    codex_launch_calibration,
    codex_preflight,
    installed_codex_version,
    read_runtime_contract,
    resolve_codex_pair,
    unbind_launch_calibration,
)
from tools.lifecycle_paths import (
    GitReadFailed,
    LifecyclePathError,
    PhysicalPath,
    blob_at,
    canonical_ref,
    committed_physical_path,
    physical_path,
    read_artifact,
    read_artifact_bytes,
)
from tools.protected_runtime_record import (
    ADAPTERS,
    NativeAdapter,
    ProtectedAdmissionError,
    _instant,
)
from tools.refusal_route import next_step, untail
from tools.worker_terminal_record import (
    FULL_SHA,
    INTEGRATION_BOUNDARY,
    CommittedReport,
    WorkerReceiptError,
    canonical_json,
    collect_receipts,
    clear_writer_provenance_cache,
    git_changed_paths,
    lifecycle_record,
    normalize_ownership,
    validate_writer_provenance,
)


#: The lawful next step each refusal's `Next:` tail names (`tools/refusal_route.py`,
#: `docs/audits/operator-findings-20261203-1439-toolkit-repair.md#OP-03`). Angle
#: brackets are the caller's own values; a toolkit executable is named through
#: `<resolved-toolkit>`, as `tools/round_close.py`'s `NEXT_*` routes name it, because a
#: consumer runs it from its own repository.
_EVIDENCE = "python3 <resolved-toolkit>/tools/round_evidence.py"
ARTIFACT_COMMIT_ARGUMENTS = (
    "--root <target> --path <path> --execute --then-commit "
    "--message-file <message> --capture-base <full base SHA> --capture-output <capture.json>"
)
ROUTE_GATE_RUN = (
    f"{_EVIDENCE} gate-run --root <root> --gate <gate> --log <log> -- <argv>"
)
ROUTE_GATE_REUSE = (
    f"{_EVIDENCE} gate-reuse --root <root> --measured <commit> "
    "--implementation-report <implementation report> --gate <gate> --command <command>"
)
ROUTE_HOST_GATE = "python3 <resolved-toolkit>/tools/host_gate_lock.py status"
ROUTE_PLAN_ADMISSION = f"{_EVIDENCE} plan-admission --guide <guide> --wave <N>"
ROUTE_PLAN_ADMISSION_CARDS = f"{ROUTE_PLAN_ADMISSION} --cards <IMPL-n,...>"
ROUTE_PLAN_ADMISSION_REPAIR = (
    f"{ROUTE_PLAN_ADMISSION} --measurement-repairs <supplement> "
    "--verification <verification report>"
)
#: A committed guide is immutable: its plan is corrected by a successor guide.
ROUTE_SUCCESSOR_GUIDE = "/impl-guide <source report>"
ROUTE_DECLARE = (
    f"{_EVIDENCE} declare --guide <guide> --wave <N> --calls <calls.json> "
    "--output <declaration.json>"
)
ROUTE_DECLARE_CARDS = f"{ROUTE_DECLARE} --cards <IMPL-n,...>"
ROUTE_DECLARE_REPAIR = (
    f"{ROUTE_DECLARE} --verification <verification report> "
    "--attempt-context <repair-preflight.json>"
)
ROUTE_START_NATIVE = (
    f"{_EVIDENCE} start-native --declaration <declaration.json> --agent <agent> "
    "--root <root>"
)
ROUTE_START_NATIVE_CONTINUE = f"{ROUTE_START_NATIVE} --continue"
_CAPTURE = f"{_EVIDENCE} capture --root <root> --expected-base <commit>"
ROUTE_CAPTURE = f"{_CAPTURE} --agent <agent> --runtime <runtime> --record <record>"
ROUTE_CAPTURE_LOST = f"{_CAPTURE} --agent <agent> --runtime <runtime> --lost <reason>"
ROUTE_CAPTURE_INTEGRATION = f"{_CAPTURE} --integration-owner <owner>"
ROUTE_CAPTURE_UNADMITTED = (
    f"{_CAPTURE} --agent <agent> --runtime <runtime> "
    "--unadmitted <docs/audits/operator-decisions-YYYYMMDD-HHMM.md#Decision>"
)
ROUTE_COLLECT = (
    f"{_EVIDENCE} collect --root <root> --guide <guide> --wave <N> "
    "--capture <capture.json> --admitted-head <commit>"
)
ROUTE_COLLECT_CARDS = f"{ROUTE_COLLECT} --cards <IMPL-n,...>"
ROUTE_COLLECT_CLOSED_BY = f"{ROUTE_COLLECT_CARDS} --closed-by <CARD>=<SIBLING>"
ROUTE_COLLECT_INTEGRATION = (
    f"{ROUTE_COLLECT} --integration-path <path> --integration-repair '<path>=<reason>'"
)
ROUTE_COLLECT_INTEGRATION_ONLY = f"{ROUTE_COLLECT} --integration-only"
ROUTE_GAP = (
    f"{_EVIDENCE} gap --root <root> --guide <guide> --wave <N> --base <commit> "
    "--head <commit> --owner <orchestrator:identity> --output <collection.json>"
)
ROUTE_ADMITTED_PROBE = (
    f"{_EVIDENCE} admitted-state --root <root> --guide <guide> "
    "--collected <collection.json> --probe --head <commit>"
)
ROUTE_ADMITTED_STATE_CARDS = f"{ROUTE_ADMITTED_PROBE} --cards <IMPL-n,...>"
ROUTE_REPAIR_PREFLIGHT = (
    f"{_EVIDENCE} repair-preflight --root <root> --guide <guide> "
    "--verification <verification report> --ledger <ledger> --cards <IMPL-n,...>"
)
ROUTE_REPAIR_PREFLIGHT_PARKED = f"{ROUTE_REPAIR_PREFLIGHT} --parked <REGISTER#D-NN>"
ROUTE_REPAIR_PREFLIGHT_EFFECT = (
    f"{_EVIDENCE} repair-preflight --root <root> --guide <guide> "
    "--verification <closing report> --ledger <ledger> --cards <IMPL-n,...> "
    "--outcome <outcome report>"
)
ROUTE_MEASUREMENT_REPAIR = (
    f"{_EVIDENCE} measurement-repair --root <root> --guide <guide> "
    "--verification <verification report> --supplement <new supplement>"
)


class RoundEvidenceError(ValueError):
    """The original facts do not establish one round's evidence."""


class OwnershipRefusal(RoundEvidenceError):
    """Carry a structured diagnosis alongside the ownership refusal."""

    def __init__(self, message: str, diagnosis: dict[str, Any]) -> None:
        super().__init__(message)
        self.diagnosis = diagnosis


def git(root: Path, *args: str, data: bytes | None = None) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(root), *args], input=data, capture_output=True, check=False
    )
    if result.returncode:
        command = (
            " ".join(args) if args[:2] == ("merge-base", "--is-ancestor") else args[0]
        )
        raise RoundEvidenceError(
            f"Git {command} refused: {result.stderr.decode().strip()}; {next_step()}"
        )
    return result.stdout


def tree(root: Path, ref: str, *paths: str) -> dict[str, str]:
    if not FULL_SHA.fullmatch(ref):
        raise RoundEvidenceError(f"commit must be a full lowercase SHA; {next_step()}")
    return {
        path.decode(): entry.decode()
        for token in git(
            root,
            "--literal-pathspecs",
            "ls-tree",
            "-rz",
            "--full-tree",
            ref,
            "--",
            *paths,
        ).split(b"\0")
        if token
        for entry, path in [token.split(b"\t", 1)]
    }


# Every tracked path is a whole-tree gate input, lifecycle documents included (a target
# gate may read them, as a guide-identity script globbing guides does). Only the gate's
# owner knows it does not, so a lifecycle path leaves the inputs solely under that
# owner's committed boundary, itself always an input: by `unread` prefix, or by a receipt
# for a role the boundary lists in `receipt_roles`.
LIFECYCLE_ROOTS = (
    "docs/audits/",
    "docs/impl-guides/",
    "docs/plumbrule/",
    "docs/cycle-state/",
)
# Beside Markdown a cycle writes data only as retained evidence; elsewhere the same
# suffix may be a manifest a tool obeys (`package.json`, `requirements.txt`).
_EVIDENCE_SUFFIXES = {".json", ".jsonl", ".txt", ".patch", ".diff", ".log"}
FULL_GATE_BOUNDARY = ".plumbrule/full-gate-boundary.json"
FULL_GATE_BOUNDARY_SCHEMA = "plumbrule-full-gate-boundary-v1"
FULL_GATE_BOUNDARY_KEYS = ("schema", "unread", "reason")
FULL_GATE_BOUNDARY_SCHEMA_V2 = "plumbrule-full-gate-boundary-v2"
# The staged roles of a lifecycle artifact: the only ones a boundary may list as
# receipt-admissible. `documentation`, `retained-evidence` and the rest never are.
LIFECYCLE_STAGED_ROLES = (
    "source",
    "guide-goal-plan",
    "implementation",
    "verification",
    "outcome-decision-merge",
)
FULL_GATE_NOT_CHECKED = ("command", "runtime", "tool versions", "environment")
# A lifecycle-only commit made by `lifecycle_gate_dispatch.py --execute --then-commit`
# carries this trailer: the gates it ran and a digest of the (path, change, blob, role)
# rows it committed; `--commit-index` writes none. The reader below re-derives the
# digest from the commit's own diff. A staged gate vouches only for the readers it ran,
# so the receipt admits a path only for a role the gate's owner has declared.
STAGED_GATE_RECEIPT_SCHEMA = "staged-gate-receipt-v1"
STAGED_GATE_RECEIPT_TRAILER = "Gate-Receipt"
_STAGED_GATE_RECEIPT_KEYS = {"schema", "gates", "roles", "digest"}
_REGULAR_MODES = {"100644", "100755"}


def staged_gate_receipt_digest(
    gates: Iterable[str], rows: Iterable[tuple[str, str, str, str]]
) -> str:
    """SHA-256 over the ordered gate IDs and the sorted (path, change, blob, role) rows."""
    body = {
        "schema": STAGED_GATE_RECEIPT_SCHEMA,
        "gates": list(gates),
        "evidence": sorted([list(row) for row in rows]),
    }
    return hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()


def staged_gate_receipt(
    gates: Sequence[str], rows: Sequence[tuple[str, str, str, str]]
) -> str:
    """The one-line trailer value naming ``gates`` and each row's role."""
    return canonical_json(
        {
            "schema": STAGED_GATE_RECEIPT_SCHEMA,
            "gates": list(gates),
            "roles": {path: role for path, _change, _blob, role in rows},
            "digest": staged_gate_receipt_digest(gates, rows),
        }
    ).rstrip("\n")


@lru_cache(maxsize=1)
def _staged_gate_planner() -> ModuleType:
    path = Path(__file__).resolve().parents[1] / "references" / "finding_guard.py"
    spec = importlib.util.spec_from_file_location("_receipt_finding_guard", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _receipt_covers(
    receipt: Mapping[str, Any], rows: Sequence[tuple[str, str, str, str]]
) -> bool:
    """Whether the receipt's digest re-derives from ``rows`` and its gates cover every role."""
    gates = receipt["gates"]
    if not (
        isinstance(gates, list)
        and gates
        and all(isinstance(gate, str) for gate in gates)
        and receipt["digest"] == staged_gate_receipt_digest(gates, rows)
    ):
        return False
    planner = _staged_gate_planner()
    for path, _change, _blob, role in rows:
        try:
            required = planner._gates_for_path_role(path, planner.StagedRole(role))
        except ValueError:
            return False
        if not {gate.value for gate in required} <= set(gates):
            return False
    return True


def _receipted_role_holds(
    root: Path, path: str, change: str, blob: str, role: str
) -> bool:
    """Whether a receipted path's committed blob is what its receipt calls it.

    Read by the staged planner's own classifier, so a receipt cannot relabel a
    guide as a report; a deletion leaves no blob to classify and never holds.
    """
    if change == "D":
        return False
    try:
        planner = _staged_gate_planner()
        if not planner._lifecycle_path(path):
            return False
        text = git(root, "cat-file", "blob", blob).decode("utf-8")
        derived = planner._classify_lifecycle(path, text)[0]
    except Exception:  # the planner refuses an unparseable blob, and so does this
        return False
    return str(derived.value) == role


def _staged_gate_commit_proof(
    root: Path, commit: str, receipt_roles: frozenset[str]
) -> tuple[set[str], set[str]]:
    """Admit only lifecycle-only single-parent changes with one exact receipt, re-derived gates and blob roles."""
    tokens = git(
        root,
        *("diff-tree", "-r", "--no-renames", "--no-abbrev", "--no-commit-id"),
        *("-z", "--raw", commit),
    ).split(b"\0")
    changes: dict[str, tuple[str, str]] = {}
    nonexecutable: set[str] = set()
    lifecycle_only = True
    for meta, name in zip(tokens[0::2], tokens[1::2], strict=False):
        old_mode, new_mode, _old, blob, change = meta.decode().lstrip(":").split()
        path = name.decode()
        deleted = change == "D"
        changes[path] = (change, "" if deleted else blob)
        if new_mode == "100644" and old_mode in {"000000", "100644"}:
            nonexecutable.add(path)
        lifecycle_only = lifecycle_only and (
            path.startswith(LIFECYCLE_ROOTS)
            and (deleted or (change in {"A", "M"} and new_mode in _REGULAR_MODES))
        )
    paths = set(changes)
    if not lifecycle_only or not paths:
        return paths, set()
    trailers = [
        line
        for line in git(
            root,
            "show",
            "-s",
            f"--format=%(trailers:key={STAGED_GATE_RECEIPT_TRAILER},valueonly,unfold)",
            commit,
        )
        .decode()
        .splitlines()
        if line.strip()
    ]
    if len(trailers) != 1:
        return paths, set()
    try:
        receipt = json.loads(
            trailers[0],
            object_pairs_hook=_unique_json_object,
            parse_constant=_refuse_constant,
        )
        if not (
            isinstance(receipt, dict)
            and set(receipt) == _STAGED_GATE_RECEIPT_KEYS
            and receipt["schema"] == STAGED_GATE_RECEIPT_SCHEMA
            and isinstance(receipt["roles"], dict)
            and set(receipt["roles"]) == paths
            and all(isinstance(role, str) for role in receipt["roles"].values())
        ):
            return paths, set()
        rows = [
            (path, change, blob, receipt["roles"][path])
            for path, (change, blob) in changes.items()
        ]
        if not _receipt_covers(receipt, rows):
            return paths, set()
    except (ValueError, RecursionError):
        return paths, set()
    return paths, {
        path
        for path, change, blob, role in rows
        if path in nonexecutable
        and role in receipt_roles
        and _receipted_role_holds(root, path, change, blob, role)
    }


def staged_gate_receipted_paths(
    root: Path, measured: str, head: str, receipt_roles: frozenset[str]
) -> frozenset[str]:
    """Admit lifecycle paths proved by every touching commit. Merges and parentless commits block reuse."""
    if not receipt_roles:
        return frozenset()
    admitted: set[str] = set()
    refused: set[str] = set()
    for line in (
        git(root, "rev-list", "--parents", f"{measured}..{head}").decode().splitlines()
    ):
        commit, *parents = line.split()
        if len(parents) != 1:
            return frozenset()
        paths, proven = _staged_gate_commit_proof(root, commit, receipt_roles)
        admitted.update(proven)
        refused.update(paths - proven)
    return frozenset(admitted - refused)


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [key for key, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("repeats a key")
    return dict(pairs)


def _refuse_constant(name: str) -> Any:
    raise ValueError(f"uses the non-JSON constant {name}")


def _undeclared_boundary() -> dict[str, Any]:
    return {
        "path": FULL_GATE_BOUNDARY,
        "declared": False,
        "unread": [],
        "receipt_roles": [],
        "error": None,
    }


def full_gate_boundary(root: Path, head_tree: Mapping[str, str]) -> dict[str, Any]:
    """Read canonical lifecycle prefixes and optional v2 receipt roles from the committed declaration."""
    found = _undeclared_boundary()
    entry = head_tree.get(FULL_GATE_BOUNDARY)
    if entry is None:
        return found
    try:
        mode, kind, blob = entry.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise ValueError("is not committed as a regular file")
        data = json.loads(
            git(root, "cat-file", "blob", blob).decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_refuse_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("must be a JSON object")
        v2 = data.get("schema") == FULL_GATE_BOUNDARY_SCHEMA_V2
        if not v2 and data.get("schema") != FULL_GATE_BOUNDARY_SCHEMA:
            raise ValueError(
                f"schema must be {FULL_GATE_BOUNDARY_SCHEMA} or "
                f"{FULL_GATE_BOUNDARY_SCHEMA_V2}"
            )
        required = {"schema", "reason"} if v2 else set(FULL_GATE_BOUNDARY_KEYS)
        optional = {"unread", "receipt_roles"} if v2 else set()
        if not required <= set(data) <= required | optional:
            raise ValueError(
                "must be an object of schema and reason, optionally unread and "
                "receipt_roles"
                if v2
                else "must be an object of exactly schema, unread and reason"
            )
        unread = data.get("unread", [])
        if not isinstance(unread, list) or not (unread or v2):
            raise ValueError("unread must be a non-empty list")
        for prefix in unread:
            if not (
                isinstance(prefix, str)
                and prefix.endswith("/")
                and "\\" not in prefix
                and prefix.startswith(LIFECYCLE_ROOTS)
                and all(part not in {"", ".", ".."} for part in prefix[:-1].split("/"))
            ):
                raise ValueError(
                    f"unread prefix {prefix!r} is not a canonical directory "
                    f"ending in '/' at or below one of {', '.join(LIFECYCLE_ROOTS)}"
                )
        if len(unread) != len(set(unread)):
            raise ValueError("unread repeats a prefix")
        receipt_roles = data.get("receipt_roles", [])
        if not isinstance(receipt_roles, list):
            raise ValueError("receipt_roles must be a list")
        for role in receipt_roles:
            if role not in LIFECYCLE_STAGED_ROLES:
                raise ValueError(
                    f"receipt_roles value {role!r} is not one of the lifecycle "
                    f"staged roles {', '.join(LIFECYCLE_STAGED_ROLES)}"
                )
        if len(receipt_roles) != len(set(receipt_roles)):
            raise ValueError("receipt_roles repeats a role")
        if not (unread or receipt_roles):
            raise ValueError("must declare a non-empty unread or receipt_roles")
        if not isinstance(data["reason"], str) or not data["reason"].strip():
            raise ValueError("reason must say why the full gate does not read them")
    except (
        RoundEvidenceError,
        UnicodeDecodeError,
        ValueError,
        RecursionError,
    ) as error:
        found["error"] = str(error)
        return found
    found.update(declared=True, unread=unread, receipt_roles=receipt_roles)
    return found


INTEGRATION_GATE = ".plumbrule/integration-gate.json"
INTEGRATION_GATE_SCHEMA = "plumbrule-integration-gate-v1"


class IntegrationGate(NamedTuple):
    """A gate's command and host gate class."""

    argv: tuple[str, ...]
    lock_class: str


def integration_gate(root: Path, commit: str = "HEAD") -> IntegrationGate | None:
    """The gate ``commit`` declares, or ``None``: the one reader of that file.

    Only the commit's tree is read, never the index or the worktree, so a staged
    edit cannot authorize itself. A Git failure is ``RoundEvidenceError``, a
    malformed declaration a plain ``ValueError`` naming why.
    """

    run = _staged_gate_planner()._git
    head = run(root, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")
    if isinstance(head, str):
        raise RoundEvidenceError(head)
    if head.returncode:
        return None
    listed = run(root, "ls-tree", "-z", commit, "--", INTEGRATION_GATE)
    if isinstance(listed, str) or listed.returncode:
        detail = listed if isinstance(listed, str) else listed.stderr.strip()
        raise RoundEvidenceError(f"cannot list {commit}: {detail}")
    records = [record for record in listed.stdout.split("\0") if record]
    if not records:
        return None
    fields = records[0].partition("\t")[0].split()
    if (
        len(records) != 1
        or len(fields) != 3
        or fields[1] != "blob"
        or fields[0] not in _REGULAR_MODES
    ):
        raise ValueError("the declaration is not committed as a regular file")
    shown = run(root, "cat-file", "blob", fields[2])
    if isinstance(shown, str) or shown.returncode:
        detail = shown if isinstance(shown, str) else shown.stderr.strip()
        raise RoundEvidenceError(f"cannot read the declaration: {detail}")
    try:
        data = json.loads(
            shown.stdout,
            object_pairs_hook=_unique_json_object,
            parse_constant=_refuse_constant,
        )
    except (ValueError, RecursionError) as error:
        raise ValueError(f"the declaration is not JSON: {error}") from error
    required = {"schema", "argv", "reason"}
    unknown = (
        data.keys() - required - {"lock_class"} if isinstance(data, dict) else set()
    )
    if not isinstance(data, dict) or not required <= data.keys() or unknown:
        raise ValueError(
            "unknown declaration keys: " + ", ".join(sorted(unknown))
            if unknown
            else "the declaration must be an object of exactly schema, argv and reason"
        )
    if data["schema"] != INTEGRATION_GATE_SCHEMA:
        raise ValueError(f"schema must be {INTEGRATION_GATE_SCHEMA}")
    argv = data["argv"]
    if (
        not isinstance(argv, list)
        or not argv
        or not all(isinstance(part, str) and part and "\0" not in part for part in argv)
    ):
        raise ValueError("argv must be a non-empty list of non-empty strings")
    if not isinstance(data["reason"], str) or not data["reason"].strip():
        raise ValueError("reason must be a non-empty string")
    lock_class = data.get("lock_class")
    if "lock_class" in data and lock_class not in host_gate_lock.LOCK_CLASSES:
        raise ValueError(
            f"lock_class must be one of {', '.join(host_gate_lock.LOCK_CLASSES)}"
        )
    lock_class = host_gate_lock.whole_gate_class(argv, lock_class)
    return IntegrationGate(tuple(argv), lock_class)


def _run_declaration(
    root: Path, command: Sequence[str], declared_at: str | None
) -> IntegrationGate:
    """What gate-run holds ``command`` to: the declaration only when it is that argv."""
    commit = "HEAD"
    if declared_at is not None:
        try:
            spec = f"{declared_at}^{{commit}}"
            found = git(root, "rev-parse", "--verify", "--end-of-options", spec)
            commit = found.decode().strip()
            git(root, "merge-base", "--is-ancestor", commit, "HEAD")
        except RoundEvidenceError as error:
            raise RoundEvidenceError(
                f"--declared-at {declared_at!r} is not a commit HEAD descends from; {next_step(ROUTE_GATE_RUN)}"
            ) from error
    try:
        declared = integration_gate(root, commit)
    except ValueError as error:
        raise RoundEvidenceError(
            f"{INTEGRATION_GATE} at {commit}: {error}; {next_step(ROUTE_GATE_RUN)}"
        ) from error
    if declared is None or declared.argv != tuple(command):
        lock_class = host_gate_lock.whole_gate_class(command)
        return IntegrationGate(tuple(command), lock_class)
    return declared


def _receipt_exemptions(root: Path, comparison: Mapping[str, Any]) -> frozenset[str]:
    try:
        return staged_gate_receipted_paths(
            root,
            comparison["measured"],
            comparison["head"],
            frozenset(comparison["boundary"]["receipt_roles"]),
        )
    except RoundEvidenceError:
        return frozenset()


def _cycle_document(path: str, old: str | None, new: str | None) -> bool:
    """A plain document written or extended; a removed one may be what a test looks for."""
    name = PurePosixPath(path)
    return (
        new is not None
        and all(
            entry is None or entry.startswith("100644 blob ") for entry in (old, new)
        )
        and (
            name.suffix == ".md"
            or name.suffix in _EVIDENCE_SUFFIXES
            and "evidence" in name.parts[:-1]
        )
    )


def _full_gate_tree_reuse(root: Path, measured: str, head: str) -> dict[str, Any]:
    """The committed-tree half of ``full_gate_reuse``."""
    result: dict[str, Any] = {
        "schema": "full-gate-reuse-v2",
        "reusable": False,
        "measured": measured,
        "head": head,
        "compares": "committed trees",
        "not_checked": list(FULL_GATE_NOT_CHECKED),
        "changed_gate_inputs": [],
        "changed_declared_unread": [],
        "changed_receipted": [],
        "boundary": _undeclared_boundary(),
        "reasons": [],
    }
    for label, ref in (("measured", measured), ("head", head)):
        try:
            result[label] = (
                git(
                    root,
                    "rev-parse",
                    "--verify",
                    "--end-of-options",
                    f"{ref}^{{commit}}",
                )
                .decode()
                .strip()
            )
        except RoundEvidenceError:
            result["reasons"].append(f"{label} {ref!r} does not resolve to a commit")
    if result["reasons"]:
        return result
    try:
        git(root, "merge-base", "--is-ancestor", result["measured"], result["head"])
    except RoundEvidenceError:
        result["reasons"].append(
            f"measured {result['measured']} is not an ancestor of head {result['head']}"
        )
        return result
    before, after = tree(root, result["measured"]), tree(root, result["head"])
    boundary = result["boundary"] = full_gate_boundary(root, after)
    unread = tuple(boundary["unread"])
    reasons: list[str] = []
    undeclared_lifecycle = False
    receipted: frozenset[str] | None = None
    for path in sorted(before.keys() | after.keys()):
        old, new = before.get(path), after.get(path)
        if old == new:
            continue
        if path.startswith(unread) and _cycle_document(path, old, new):
            result["changed_declared_unread"].append(path)
            continue
        if path.startswith(LIFECYCLE_ROOTS):
            if receipted is None:
                receipted = _receipt_exemptions(root, result)
            if path in receipted:
                result["changed_receipted"].append(path)
                continue
        result["changed_gate_inputs"].append(path)
        if path == FULL_GATE_BOUNDARY:
            reasons.append(
                f"gate input changed: {path} (the committed full-gate boundary "
                "is always a gate input)"
            )
        elif path.startswith(unread):
            reasons.append(
                f"gate input changed: {path} (unread exempts only cycle documents that still stand)"
            )
        elif path.startswith(LIFECYCLE_ROOTS):
            undeclared_lifecycle = True
            reasons.append(
                f"gate input changed: {path} (no committed boundary "
                f"{FULL_GATE_BOUNDARY} declares it unread)"
            )
        else:
            reasons.append(f"gate input changed: {path}")
    if undeclared_lifecycle and boundary["error"] is not None:
        reasons.append(
            f"boundary {FULL_GATE_BOUNDARY} is malformed and exempts nothing: "
            f"{boundary['error']}"
        )
    result["reasons"] = reasons
    result["reusable"] = not reasons
    return result


# The recorded identity of one completed whole-tree gate run. The producer records it
# from the real process; the consumer re-probes the same names in its own environment
# and compares. Nothing here executes a command read from a report: a recorded argv or
# path is compared, never run. Only a declared Python interpreter, resolved by name,
# runs the code-owned identity snippet below.
FULL_GATE_RUN_SCHEMA = "full-gate-run-v1"
# The implementation-report section. Deliberately not "## Full-gate evidence",
# which names the owner section of references/protected-delivery-evidence.md.
FULL_GATE_RUNS_HEADING = "## Full-gate runs"
# The verification report's two Global checks gate names, plus a project's
# whole-set acceptance command.
WHOLE_TREE_GATES = ("full regression", "quality gates")
FULL_GATE_NAMES = (*WHOLE_TREE_GATES, "acceptance sweep")
# Non-secret selectors that change gate results. Recorded only as digests.
FULL_GATE_ENVIRONMENT = (
    "CI",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "LIFECYCLE_GATE_SCOPE",
    "LIFECYCLE_GATE_STAGED_PATHS",
    "NODE_OPTIONS",
    "NODE_PATH",
    "PATH",
    "PLUMBRULE_PYTHON",
    "PYTHONHASHSEED",
    "PYTHONHOME",
    "PYTHONPATH",
    "TZ",
    "VIRTUAL_ENV",
)
# Tools the suite and the quality block start beside argv[0]: an identity records
# each one that resolves on its PATH, so reuse sees their drift too (OP-01).
FULL_GATE_TOOLS = ("git", "node", "shellcheck")
FULL_GATE_RUN_KEYS = frozenset(
    {
        "schema",
        "gates",
        "argv",
        "measured",
        "exit",
        "started_at",
        "ended_at",
        "log_sha256",
        "log_bytes",
        "last_line",
        "executables",
        "pythons",
        "environment",
    }
)
FULL_GATE_UNREAD_READS = "unread_reads"
FULL_GATE_UNREAD_READS_KEPT = 10  # one is enough to refuse; a report holds the record
FULL_GATE_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# A guard, not a guarantee: a declared selector is digested into a committed
# report, so a name that usually holds a credential is refused outright.
FULL_GATE_SECRET_NAME = re.compile(
    r"(?i)(secret|token|pass|pwd|credential|api[_-]?key|(?:^|_)key(?:$|_)|private"
    r"|cookie|session|auth|(?:^|_)pat(?:$|_)|dsn|(?:^|_)url(?:$|_)|signing)"
)
# Only a file named like a Python interpreter is ever started by the identity
# probe, so a name read back from a report can start nothing else.
FULL_GATE_PYTHON_NAME = re.compile(r"^python[0-9.]*$")
FULL_GATE_INSTANT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
FULL_GATE_HEX64 = re.compile(r"^[0-9a-f]{64}$")
FULL_GATE_ENV_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
# The selector values themselves, written by `gate-run` beside its log and never
# into a report: the record's digests alone cannot be re-probed by a verifier whose
# own PATH differs. `gate-reuse --environment` adopts them only after each value
# re-derives its recorded digest.
FULL_GATE_ENVIRONMENT_SCHEMA = "full-gate-environment-v1"
FULL_GATE_ENVIRONMENT_SUFFIX = ".environment.json"
FULL_GATE_LAST_LINE = 240
FULL_GATE_PYTHON_TIMEOUT = 60
FULL_GATE_PYTHON_SNIPPET = """\
import importlib.metadata
import json
import sys

rows = set()
for distribution in importlib.metadata.distributions():
    metadata = distribution.metadata
    name = (metadata.get("Name") if metadata is not None else None) or ""
    version = (metadata.get("Version") if metadata is not None else None) or ""
    rows.add(f"{name}=={version}".lower())
print(json.dumps({"version": sys.version, "distributions": sorted(rows)}))
"""


def _utc_instant() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _repository_relative(name: str) -> bool:
    return (
        "/" in name
        and not name.startswith("/")
        and "\\" not in name
        and ".." not in name.split("/")
    )


def _child_path(root: Path, environ: Mapping[str, str] | None = None) -> str:
    """PATH as the gate's own child resolves it: relative entries against ``root``."""
    path = (os.environ if environ is None else environ).get("PATH", os.defpath)
    return os.pathsep.join(
        entry if os.path.isabs(entry) else os.path.join(root, entry)
        for entry in path.split(os.pathsep)
    )


def _recorded_path(root: Path, located: Path) -> str:
    """A located file's real path, repository-relative when it lies in ``root``.

    Relative inside the repository, so another checkout of the same commit
    compares equal; absolute outside it, as a base interpreter is.
    """
    real = Path(os.path.realpath(located))
    base = Path(os.path.realpath(root))
    return real.relative_to(base).as_posix() if real.is_relative_to(base) else str(real)


def _resolve_gate_name(
    root: Path, name: object, kind: str, environ: Mapping[str, str] | None = None
) -> Path:
    """Resolve via the child's PATH or a safe path. Keep symlink paths to preserve interpreter environment."""
    if not isinstance(name, str) or not name or "\0" in name:
        raise RoundEvidenceError(
            f"{kind} name must be a non-empty string; {next_step(ROUTE_GATE_RUN)}"
        )
    if "/" not in name:
        found = shutil.which(name, path=_child_path(root, environ))
        if found is None:
            raise RoundEvidenceError(
                f"{kind} {name!r} does not resolve on PATH; {next_step(ROUTE_GATE_RUN)}"
            )
        candidate = Path(os.path.abspath(found))
    elif name.startswith("/"):
        candidate = Path(name)
    elif _repository_relative(name):
        candidate = root / name
    else:
        raise RoundEvidenceError(
            f"{kind} {name!r} is not a bare name, an absolute path or a contained "
            f"repository-relative path; {next_step(ROUTE_GATE_RUN)}"
        )
    if kind == "python" and not FULL_GATE_PYTHON_NAME.fullmatch(candidate.name):
        raise RoundEvidenceError(
            f"python {name!r} is not named like a Python interpreter "
            f"(python, python3, python3.12); {next_step(ROUTE_GATE_RUN)}"
        )
    try:
        mode = Path(os.path.realpath(candidate)).stat().st_mode
    except OSError:
        mode = 0
    if not stat.S_ISREG(mode):
        raise RoundEvidenceError(
            f"{kind} {name!r} does not resolve to an existing regular file; {next_step(ROUTE_GATE_RUN)}"
        )
    return candidate


def _argv_files(root: Path, argv: Sequence[str]) -> list[str]:
    """Each argument after argv[0] naming an existing file outside ``root``.

    A relative argument is read from ``root``, where the gate starts, and each
    is named by its absolute path. A file inside the repository is the
    committed-tree comparison's and is never digested twice.
    """
    base = Path(os.path.realpath(root))
    return [
        located
        for located in (os.path.join(base, part) for part in argv[1:])
        if os.path.isfile(located)
        and not Path(os.path.realpath(located)).is_relative_to(base)
    ]


def _python_identity(
    root: Path, name: str, environ: Mapping[str, str] | None = None
) -> dict[str, Any]:
    interpreter = _resolve_gate_name(root, name, "python", environ)
    environment = os.environ if environ is None else dict(environ)
    try:
        # `-P` keeps the checkout off sys.path while `/` avoids a writable temp
        # directory; invoking the located interpreter preserves its venv.
        answer = subprocess.run(
            [str(interpreter), "-B", "-P", "-c", FULL_GATE_PYTHON_SNIPPET],
            cwd="/",
            env=environment,
            timeout=FULL_GATE_PYTHON_TIMEOUT,
            capture_output=True,
            check=False,
        )
        if answer.returncode and re.search(
            rb"(?im)^unknown option: -P(?:\r?\n|$)", answer.stderr
        ):
            with tempfile.TemporaryDirectory(
                prefix="plumbrule-python-identity-"
            ) as empty:
                answer = subprocess.run(
                    [str(interpreter), "-B", "-c", FULL_GATE_PYTHON_SNIPPET],
                    cwd=empty,
                    env=environment,
                    timeout=FULL_GATE_PYTHON_TIMEOUT,
                    capture_output=True,
                    check=False,
                )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RoundEvidenceError(
            f"python {name!r} did not answer the identity probe: {error}; {next_step(ROUTE_GATE_RUN)}"
        ) from error
    try:
        if answer.returncode:
            raise ValueError(f"exited {answer.returncode}")
        data = json.loads(
            answer.stdout.decode("utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_refuse_constant,
        )
        if (
            not isinstance(data, dict)
            or set(data) != {"version", "distributions"}
            or not isinstance(data["version"], str)
            or not isinstance(data["distributions"], list)
            or not all(isinstance(row, str) for row in data["distributions"])
        ):
            raise ValueError("answered no version and distributions")
    except (UnicodeDecodeError, ValueError, RecursionError) as error:
        detail, route = untail(error, ROUTE_GATE_RUN)
        raise RoundEvidenceError(
            f"python {name!r} did not answer the identity probe: {detail}; {next_step(route)}"
        ) from error
    rows = sorted({row.lower() for row in data["distributions"]})
    return {
        "path": _recorded_path(root, interpreter),
        "version": data["version"],
        "distributions": len(rows),
        "distributions_sha256": hashlib.sha256(
            "\n".join(rows).encode("utf-8")
        ).hexdigest(),
    }


def _environment_name_error(name: object) -> str | None:
    if not isinstance(name, str) or not FULL_GATE_ENV_NAME.fullmatch(name):
        return f"environment selector {name!r} is not a variable name"
    if FULL_GATE_SECRET_NAME.search(name):
        return f"environment selector {name} looks secret and is never recorded"
    return None


def _selector_digest(value: str | None) -> str | None:
    if value is None:
        return None
    encoded = value.encode("utf-8", "surrogateescape")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _executable_identity(
    root: Path, name: str, environ: Mapping[str, str]
) -> dict[str, str]:
    """One executable's recorded path and SHA-256: resolved and hashed, never run."""
    located = _resolve_gate_name(root, name, "executable", environ)
    try:
        digest = _file_sha256(Path(os.path.realpath(located)))
    except OSError as unreadable:
        raise RoundEvidenceError(
            f"executable {name!r} cannot be read: {unreadable}; {next_step(ROUTE_GATE_RUN)}"
        ) from unreadable
    return {"path": _recorded_path(root, located), "sha256": digest}


def full_gate_identity(
    root: Path,
    executables: Sequence[str],
    pythons: Sequence[str],
    environment_names: Sequence[str],
    environ: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Hash resolved tools and environment values. Run only the owned Python identity snippet."""
    environment = os.environ if environ is None else environ
    root = Path(os.path.realpath(root))
    found: dict[str, Any] = {"executables": {}, "pythons": {}, "environment": {}}
    tools = [
        name
        for name in FULL_GATE_TOOLS
        if shutil.which(name, path=_child_path(root, environment))
    ]
    for name in dict.fromkeys([*executables, *tools]):
        found["executables"][name] = _executable_identity(root, name, environment)
    for name in pythons:
        found["pythons"][name] = _python_identity(root, name, environment)
    for name in sorted({*FULL_GATE_ENVIRONMENT, *environment_names}):
        error = _environment_name_error(name)
        if error is not None:
            raise RoundEvidenceError(f"{error}; {next_step(ROUTE_GATE_RUN)}")
        found["environment"][name] = _selector_digest(environment.get(name))
    return found


def _clean_head(root: Path, gitlinks: Sequence[str] = ()) -> str:
    status_args = ("status", "--porcelain=v1", "-z", "--untracked-files=all")
    dirty = git(root, *status_args)
    if gitlinks and not dirty:
        dirty = git(
            root,
            "--literal-pathspecs",
            *status_args,
            "--ignore-submodules=none",
            "--",
            *gitlinks,
        )
    if dirty:
        paths = sorted(
            token[3:].decode("utf-8", "replace")
            for token in dirty.split(b"\0")
            if len(token) > 3
        )
        raise RoundEvidenceError(
            "the checkout is not clean, so a gate run would not measure a commit: "
            + ", ".join(paths)
            + "; "
            + next_step(ROUTE_GATE_RUN)
        )
    return (
        git(root, "rev-parse", "--verify", "--end-of-options", "HEAD^{commit}")
        .decode()
        .strip()
    )


def _rewind_atimes(root: Path, paths: Sequence[str]) -> dict[str, int]:
    """Set the access times back so that the next read of a file moves its own.

    `os.utime` always sets both times, and the new ctime makes the gate's own
    `git status` read every file; `touch -a` leaves the ctime alone on APFS. Where
    it does not, such a gate reads as one that opened them and runs again.
    """
    for start in range(0, len(paths), 500):
        subprocess.run(
            ["touch", "-a", "-t", "200001010000", "--", *paths[start : start + 500]],
            cwd=root,
            check=True,
            capture_output=True,
        )
    return {path: (root / path).lstat().st_atime_ns for path in paths}


def _read_since(root: Path, armed: Mapping[str, int]) -> list[str]:
    return [
        path
        for path, atime in armed.items()
        if (root / path).lstat().st_atime_ns > atime
    ]


def _arm_unread_tracking(root: Path, measured: str) -> dict[str, int] | None:
    """The declared-unread files and their access times; None when unmeasurable."""
    try:
        boundary = full_gate_boundary(root, tree(root, measured, FULL_GATE_BOUNDARY))
        prefixes = boundary["unread"]
        if not prefixes:
            return None
        paths = sorted(
            path
            for path, entry in tree(root, measured, *prefixes).items()
            if entry.split()[0] in _REGULAR_MODES
        )
        if not paths:
            return None  # no document stood there, so the run says nothing about one
        # Git reads a file whose mtime shares the second of a fresh checkout's index;
        # an index written after that second ends the doubt before the gate starts.
        index = Path(
            git(root, "rev-parse", "--path-format=absolute", "--git-path", "index")
            .decode()
            .removesuffix("\n")
        )
        time.sleep(min(1, max(0, index.stat().st_mtime_ns // 10**9 + 1 - time.time())))
        git(
            root,
            *("update-index", "--refresh", "--ignore-submodules"),
            "--force-write-index",
        )
        probe = _rewind_atimes(root, paths[:1])
        with (root / paths[0]).open("rb") as stream:
            stream.read(1)
        return _rewind_atimes(root, paths) if _read_since(root, probe) else None
    except (
        OSError,
        subprocess.CalledProcessError,
        RoundEvidenceError,
        ValueError,
    ):
        return None


def _inside(root: Path, directory: Path) -> bool:
    """Whether ``directory`` lies in ``root``, by file identity rather than spelling."""
    target = os.stat(root)
    for ancestor in (directory, *directory.parents):
        try:
            if os.path.samestat(os.stat(ancestor), target):
                return True
        except OSError:
            continue
    return False


class HostGateRefusal(RoundEvidenceError):
    """The gate was refused by the host gate lock or ended at its limit: no record."""

    def __init__(
        self, label: str, status: int, message: str, route: str = ROUTE_HOST_GATE
    ) -> None:
        self.label, self.status = label, status
        super().__init__(f"{message}; gate-run recorded nothing; {next_step(route)}")


@contextlib.contextmanager
def _host_gate(purpose: str, lock_class: str) -> Iterator[None]:
    try:
        with host_gate_lock.hold(purpose, lock_class=lock_class):
            yield
    except host_gate_lock.HostGateInterrupted as error:
        raise HostGateRefusal("HOST_GATE_INTERRUPTED", 130, str(error)) from error
    except host_gate_lock.HostGateBusy as error:
        raise HostGateRefusal(
            "HOST_GATE_BUSY", host_gate_lock.BUSY_EXIT, str(error)
        ) from error
    except host_gate_lock.HostGateUnavailable as error:
        raise HostGateRefusal(
            "HOST_GATE_UNAVAILABLE", host_gate_lock.UNAVAILABLE_EXIT, str(error)
        ) from error


def full_gate_run(
    root: Path,
    gates: Sequence[str],
    argv: Sequence[str],
    *,
    executables: Sequence[str] = (),
    pythons: Sequence[str] = (),
    environment: Sequence[str] = (),
    log: Path,
    gitlinks: Sequence[str] = (),
    declared_at: str | None = None,
) -> dict[str, Any]:
    """Run one whole-tree gate over a clean checkout and record its identity.

    Identity comes from the gate's own environment, captured before the run; the
    checkout is clean before and after; ``log`` is outside the repository. ``exit``
    is recorded even when non-zero, selector values go to
    ``<log>.environment.json``, and outside argv files are recorded as executables.
    Its class: the declaration at HEAD, or at its ancestor ``declared_at``.
    """
    root = Path(os.path.realpath(root))
    gate_names = list(gates)
    if not gate_names:
        raise RoundEvidenceError(
            f"gate-run needs at least one --gate; {next_step(ROUTE_GATE_RUN)}"
        )
    for gate in gate_names:
        if gate not in FULL_GATE_NAMES:
            raise RoundEvidenceError(
                f"gate {gate!r} is not one of {', '.join(FULL_GATE_NAMES)}; {next_step(ROUTE_GATE_RUN)}"
            )
    if len(set(gate_names)) != len(gate_names):
        raise RoundEvidenceError(
            f"gate-run repeats a --gate; {next_step(ROUTE_GATE_RUN)}"
        )
    command = list(argv)
    if not command or not all(isinstance(part, str) and part for part in command):
        raise RoundEvidenceError(
            f"gate-run needs the gate argv after --; {next_step(ROUTE_GATE_RUN)}"
        )
    for name in environment:
        error = _environment_name_error(name)
        if error is not None:
            raise RoundEvidenceError(f"{error}; {next_step(ROUTE_GATE_RUN)}")
    interpreters = list(dict.fromkeys(pythons))
    if (
        FULL_GATE_PYTHON_NAME.fullmatch(PurePosixPath(command[0]).name)
        and command[0] not in interpreters
    ):
        # A gate started by an interpreter records that interpreter's
        # distributions too, or a changed virtual environment would pass.
        interpreters.append(command[0])
    if not interpreters and FULL_GATE_PYTHON_NAME.fullmatch(
        PurePosixPath(sys.executable).name
    ):
        # No --python and no interpreter starting the gate: record the running
        # one, or the bound record is accepted now and refused at reuse.
        interpreters.append(sys.executable)
    declared = _run_declaration(root, command, declared_at)
    with _host_gate(
        f"round_evidence.py gate-run {' '.join(sorted(gate_names))} in {root}",
        declared.lock_class,
    ):
        measured = _clean_head(root, gitlinks)
        log = Path(log)
        real_root = Path(os.path.realpath(root))
        if log.exists() or log.is_symlink():
            raise RoundEvidenceError(
                f"log {log} already exists; {next_step(ROUTE_GATE_RUN)}"
            )
        if not log.parent.is_dir():
            raise RoundEvidenceError(
                f"log directory {log.parent} does not exist; {next_step(ROUTE_GATE_RUN)}"
            )
        log = Path(os.path.realpath(log.parent)) / log.name
        if _inside(real_root, log.parent):
            raise RoundEvidenceError(
                f"log {log} lies inside the repository and would dirty the measured tree; {next_step(ROUTE_GATE_RUN)}"
            )
        values = log.with_name(log.name + FULL_GATE_ENVIRONMENT_SUFFIX)
        if values.exists() or values.is_symlink():
            raise RoundEvidenceError(
                f"environment file {values} already exists; {next_step(ROUTE_GATE_RUN)}"
            )
        environ = os.environ.copy()
        identity = full_gate_identity(
            root,
            list(
                dict.fromkeys([command[0], *executables, *_argv_files(root, command)])
            ),
            interpreters,
            environment,
            environ,
        )
        started_at = _utc_instant()
        try:
            with log.open("xb") as stream:
                watched = _arm_unread_tracking(root, measured)
                returncode = host_gate_lock.spawn(
                    command,
                    cwd=root,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    env=environ,
                )
        except (FileNotFoundError, PermissionError) as error:
            log.unlink(missing_ok=True)
            raise RoundEvidenceError(
                f"gate {command[0]!r} did not start: {error}; {next_step(ROUTE_GATE_RUN)}"
            ) from error
        ended_at = _utc_instant()
        observed: dict[str, list[str]] = {}
        if watched is not None:
            with contextlib.suppress(OSError):
                read = _read_since(root, watched)
                observed[FULL_GATE_UNREAD_READS] = read[:FULL_GATE_UNREAD_READS_KEPT]
        changed = f"the gate (exit {returncode}) changed the checkout; its run does not measure {measured}"
        try:
            after = _clean_head(root, gitlinks)
        except RoundEvidenceError as error:
            raise RoundEvidenceError(f"{changed}: {error}") from error
        if after != measured:
            raise RoundEvidenceError(
                f"{changed}: HEAD is now {after}; {next_step(ROUTE_GATE_RUN)}"
            )
        output = log.read_bytes()
        lines = [
            line.strip()
            for line in output.decode("utf-8", "replace").splitlines()
            if line.strip()
        ]
        # ASCII-escaped, so a value holding undecodable bytes (surrogateescape)
        # survives the round trip and still re-derives its recorded digest.
        with values.open("x", encoding="ascii") as stream:
            json.dump(
                {
                    "schema": FULL_GATE_ENVIRONMENT_SCHEMA,
                    "measured": measured,
                    "environment": {
                        name: environ.get(name) for name in identity["environment"]
                    },
                },
                stream,
                sort_keys=True,
                separators=(",", ":"),
            )
            stream.write("\n")
        return {
            "schema": FULL_GATE_RUN_SCHEMA,
            "gates": sorted(gate_names),
            "argv": command,
            "measured": measured,
            "exit": returncode,
            "started_at": started_at,
            "ended_at": ended_at,
            "log_sha256": hashlib.sha256(output).hexdigest(),
            "log_bytes": len(output),
            "last_line": lines[-1][:FULL_GATE_LAST_LINE].rstrip() if lines else "",
            **identity,
            **observed,
        }


def _nonnegative_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _hex64(value: object) -> bool:
    return isinstance(value, str) and bool(FULL_GATE_HEX64.fullmatch(value))


def _recorded_path_shape(value: object) -> bool:
    """An absolute path, or a repository-relative one without ``..``."""
    return (
        isinstance(value, str)
        and bool(value)
        and "\\" not in value
        and "\0" not in value
        and (value.startswith("/") or ".." not in value.split("/"))
    )


def _full_gate_record(data: object) -> dict[str, Any]:
    """Validate one parsed record's exact keys and value shapes."""
    if not isinstance(data, dict):
        raise ValueError("is not a JSON object")
    keys = set(data) - {FULL_GATE_UNREAD_READS}
    if keys != FULL_GATE_RUN_KEYS:
        missing = sorted(FULL_GATE_RUN_KEYS - keys)
        extra = sorted(keys - FULL_GATE_RUN_KEYS)
        raise ValueError(
            "must hold exactly the full-gate-run-v1 keys"
            + (f"; missing {', '.join(missing)}" if missing else "")
            + (f"; unexpected {', '.join(extra)}" if extra else "")
        )
    if data["schema"] != FULL_GATE_RUN_SCHEMA:
        raise ValueError(f"schema must be {FULL_GATE_RUN_SCHEMA}")
    if FULL_GATE_UNREAD_READS in data:
        reads = data[FULL_GATE_UNREAD_READS]
        if not (
            isinstance(reads, list)
            and all(
                isinstance(path, str) and path.startswith(LIFECYCLE_ROOTS)
                for path in reads
            )
            and reads == sorted(set(reads))
        ):
            raise ValueError(
                f"{FULL_GATE_UNREAD_READS} must be a sorted unique list of lifecycle paths"
            )
    gates = data["gates"]
    if (
        not isinstance(gates, list)
        or not gates
        or not all(gate in FULL_GATE_NAMES for gate in gates)
        or gates != sorted(set(gates))
    ):
        raise ValueError(
            "gates must be a non-empty sorted unique list of "
            + ", ".join(FULL_GATE_NAMES)
        )
    argv = data["argv"]
    if (
        not isinstance(argv, list)
        or not argv
        or not all(isinstance(part, str) and part for part in argv)
    ):
        raise ValueError("argv must be a non-empty list of non-empty strings")
    if not isinstance(data["measured"], str) or not FULL_SHA.fullmatch(
        data["measured"]
    ):
        raise ValueError("measured must be a full lowercase commit SHA")
    if not isinstance(data["exit"], int) or isinstance(data["exit"], bool):
        raise ValueError("exit must be an integer")
    for key in ("started_at", "ended_at"):
        value = data[key]
        try:
            if not isinstance(value, str) or not FULL_GATE_INSTANT.fullmatch(value):
                raise ValueError
            datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            raise ValueError(
                f"{key} must be a UTC YYYY-MM-DDTHH:MM:SSZ instant"
            ) from None
    if data["ended_at"] < data["started_at"]:
        raise ValueError("ended_at precedes started_at")
    if not _hex64(data["log_sha256"]):
        raise ValueError("log_sha256 must be 64 lowercase hex")
    if not _nonnegative_int(data["log_bytes"]):
        raise ValueError("log_bytes must be a non-negative integer")
    last = data["last_line"]
    if (
        not isinstance(last, str)
        or len(last) > FULL_GATE_LAST_LINE
        or last != last.strip()
        or "\n" in last
        or "\r" in last
    ):
        raise ValueError(
            f"last_line must be one stripped line of at most {FULL_GATE_LAST_LINE} characters"
        )
    executables = data["executables"]
    if not isinstance(executables, dict) or argv[0] not in executables:
        raise ValueError("executables must be an object naming argv[0] as written")
    for name, entry in executables.items():
        if (
            not name
            or not isinstance(entry, dict)
            or set(entry) != {"path", "sha256"}
            or not _recorded_path_shape(entry["path"])
            or not _hex64(entry["sha256"])
        ):
            raise ValueError(f"executable {name!r} needs a recorded path and a sha256")
    pythons = data["pythons"]
    if not isinstance(pythons, dict):
        raise ValueError("pythons must be an object")
    if FULL_GATE_PYTHON_NAME.fullmatch(PurePosixPath(argv[0]).name) and (
        argv[0] not in pythons
    ):
        raise ValueError("an interpreter that starts the gate must be one of pythons")
    for name, entry in pythons.items():
        if (
            not name
            or not FULL_GATE_PYTHON_NAME.fullmatch(PurePosixPath(name).name)
            or (
                "/" in name
                and not name.startswith("/")
                and not _repository_relative(name)
            )
        ):
            raise ValueError(
                f"python {name!r} must be an interpreter's bare, absolute or "
                "repository-relative name"
            )
        if (
            not isinstance(entry, dict)
            or set(entry)
            != {"path", "version", "distributions", "distributions_sha256"}
            or not _recorded_path_shape(entry["path"])
            or not isinstance(entry["version"], str)
            or not _nonnegative_int(entry["distributions"])
            or not _hex64(entry["distributions_sha256"])
        ):
            raise ValueError(
                f"python {name!r} needs path, version, distributions and "
                "distributions_sha256"
            )
    environment = data["environment"]
    if not isinstance(environment, dict):
        raise ValueError("environment must be an object")
    missing_selectors = sorted(set(FULL_GATE_ENVIRONMENT) - set(environment))
    if missing_selectors:
        raise ValueError(
            "environment omits the code-owned selectors " + ", ".join(missing_selectors)
        )
    for name, value in environment.items():
        error = _environment_name_error(name)
        if error is not None:
            raise ValueError(error)
        if value is not None and not (
            isinstance(value, str) and FULL_GATE_ENV_DIGEST.fullmatch(value)
        ):
            raise ValueError(
                f"environment {name} must be null or sha256:<64 hex>, never a value"
            )
    return data


def full_gate_records(text: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Read well-formed full-gate-run-v1 rows from the report's Full-gate runs section."""
    tokens = MarkdownIt("commonmark").parse(text)
    title = FULL_GATE_RUNS_HEADING.removeprefix("## ")
    starts = [
        index
        for index, token in enumerate(tokens)
        if token.type == "heading_open"
        and token.tag == "h2"
        and tokens[index + 1].content.strip() == title
    ]
    if not starts:
        return [], []
    if len(starts) > 1:
        return [], [f"{FULL_GATE_RUNS_HEADING} appears {len(starts)} times"]
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    number = 0
    for token in tokens[starts[0] + 3 :]:
        if token.type == "heading_open" and token.tag in {"h1", "h2"}:
            break
        if (
            token.type != "fence"
            or token.level != 0
            or token.info.strip().split(" ", 1)[0] != "json"
        ):
            continue
        number += 1
        try:
            records.append(
                _full_gate_record(
                    json.loads(
                        token.content,
                        object_pairs_hook=_unique_json_object,
                        parse_constant=_refuse_constant,
                    )
                )
            )
        except (ValueError, RecursionError) as error:
            errors.append(f"{FULL_GATE_RUNS_HEADING} record {number}: {error}")
    return records, errors


def _report_path_error(path: str) -> str | None:
    pure = PurePosixPath(path)
    if (
        not path
        or pure.is_absolute()
        or ".." in pure.parts
        or "\\" in path
        or not path.endswith(".md")
    ):
        return (
            f"implementation report {path!r} is not a repository-relative Markdown path"
        )
    return None


def recorded_environment(
    path: Path, record: Mapping[str, Any]
) -> tuple[dict[str, str | None], list[str]]:
    """The selector values ``gate-run`` wrote beside the log of ``record``'s run.

    Refused unless the file is exactly a full-gate-environment-v1 object whose
    ``measured`` and selector names are the record's and whose every value
    re-derives the record's digest; a refusal yields no values to re-probe under.
    """
    label = f"environment file {path}"
    try:
        data = json.loads(
            Path(path).read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_object,
            parse_constant=_refuse_constant,
        )
    except (OSError, UnicodeDecodeError, ValueError, RecursionError) as error:
        return {}, [f"{label} cannot be read: {error}"]
    if not isinstance(data, dict) or set(data) != {"schema", "measured", "environment"}:
        return {}, [
            f"{label} must be an object of exactly schema, measured and environment"
        ]
    reasons: list[str] = []
    if data["schema"] != FULL_GATE_ENVIRONMENT_SCHEMA:
        reasons.append(f"{label}: schema must be {FULL_GATE_ENVIRONMENT_SCHEMA}")
    if data["measured"] != record["measured"]:
        reasons.append(
            f"{label} measures {data['measured']!r}, not the reused run's "
            f"{record['measured']}"
        )
    values = data["environment"]
    if not isinstance(values, dict):
        return {}, [*reasons, f"{label}: environment must be an object"]
    recorded = record["environment"]
    reasons.extend(
        f"{label} names {name}, a selector the run did not record"
        for name in sorted(set(values) - set(recorded))
    )
    reasons.extend(
        f"{label} omits {name}, a selector the run recorded"
        for name in sorted(set(recorded) - set(values))
    )
    for name in sorted(set(values) & set(recorded)):
        value = values[name]
        if value is not None and not isinstance(value, str):
            reasons.append(f"{label}: {name} must be a string or null")
        elif _selector_digest(value) != recorded[name]:
            reasons.append(f"{label}: {name} does not re-derive the recorded digest")
    return ({} if reasons else values), reasons


def _identity_mismatches(
    root: Path, record: Mapping[str, Any], environ: Mapping[str, str] | None = None
) -> list[str]:
    """Re-probe what ``record`` names in the current environment, or in ``environ``
    when given, and compare."""
    environment = os.environ if environ is None else environ
    root = Path(os.path.realpath(root))
    mismatches: list[str] = []
    for name, recorded in record["executables"].items():
        try:
            now = _executable_identity(root, name, environment)
        except RoundEvidenceError as error:
            mismatches.append(f"executable {name}: {untail(error)[0]}")
            continue
        if now["path"] != recorded["path"]:
            mismatches.append(
                f"executable {name}: path {recorded['path']} recorded, "
                f"{now['path']} now"
            )
        if now["sha256"] != recorded["sha256"]:
            mismatches.append(
                f"executable {name}: sha256 {recorded['sha256']} recorded, "
                f"{now['sha256']} now"
            )
    for name, recorded in record["pythons"].items():
        try:
            now = _python_identity(root, name, environment)
        except RoundEvidenceError as error:
            mismatches.append(f"python {name}: {untail(error)[0]}")
            continue
        mismatches.extend(
            f"python {name}: {key} {recorded[key]!r} recorded, {now[key]!r} now"
            for key in ("path", "version", "distributions", "distributions_sha256")
            if now[key] != recorded[key]
        )
    # The record's selector names were validated when it was read.
    for name, recorded in sorted(record["environment"].items()):
        digest = _selector_digest(environment.get(name))
        if digest != recorded:
            before = "unset" if recorded is None else "set"
            after = "unset" if digest is None else "set"
            mismatches.append(
                f"environment selector {name} differs from the recorded run "
                f"(recorded {before}, now {after})"
            )
    return mismatches


def full_gate_reuse(
    root: Path,
    measured: str,
    head: str = "HEAD",
    *,
    implementation_report: str | None = None,
    gate: str | None = None,
    command: str | None = None,
    environment: Path | None = None,
) -> dict[str, Any]:
    """Whether any gate input differs between the committed trees of ``measured``
    and ``head``, and, in identity mode, whether the recorded run is the one the
    verifier would run.

    Reusable only when both resolve to commits, ``measured`` is ``head`` or its
    ancestor, and every differing path is a document under a prefix the full-gate
    boundary at ``head`` declares unread or was changed only by commits receipted
    for a role in its ``receipt_roles``. The boundary is itself a gate input, so
    reuse admits only a declaration unchanged since the run. Without
    ``implementation_report``, ``gate`` and ``command`` only committed trees are
    compared: the command, runtime, tool versions and environment are ``not_checked``.

    With all three, the ``implementation_report`` committed at ``head`` must hold
    exactly one exit-0 full-gate-run-v1 record of ``gate`` at ``measured`` whose argv
    equals ``command`` and binds each file outside the repository it names, and whose
    executables, pythons and environment selectors re-probe identically now. A
    recorded read under an unread prefix defeats reuse that relies on unread. The
    recorded argv is never executed. With ``environment`` (the run's
    ``<log>.environment.json``) the re-probe runs under the recorded selector values,
    once every value re-derives the record's digest; a refused file re-probes nothing.
    """
    if environment is not None and implementation_report is None:
        raise RoundEvidenceError(
            "gate-reuse --environment needs --implementation-report, --gate and "
            f"--command; {next_step(ROUTE_GATE_REUSE)}"
        )
    identity_mode = (implementation_report, gate, command)
    if any(value is not None for value in identity_mode):
        missing = [
            label
            for label, value in zip(
                ("implementation_report", "gate", "command"), identity_mode, strict=True
            )
            if value is None
        ]
        if missing:
            raise RoundEvidenceError(
                "gate-reuse identity mode needs implementation_report, gate and "
                f"command; missing {', '.join(missing)}; {next_step(ROUTE_GATE_REUSE)}"
            )
    result = _full_gate_tree_reuse(root, measured, head)
    if implementation_report is None or result["reasons"]:
        return result
    assert gate is not None and command is not None
    # Not reusable until every identity check below has run and passed.
    result.update(
        schema="full-gate-reuse-v3",
        reusable=False,
        compares="committed trees and the recorded run identity",
        not_checked=[],
    )
    identity: dict[str, Any] = {
        "report": implementation_report,
        "gate": gate,
        "argv": None,
        "record": None,
        "mismatches": [],
    }
    result["identity"] = identity
    reasons: list[str] = []
    result["reasons"] = reasons
    if gate not in FULL_GATE_NAMES:
        reasons.append(f"gate {gate!r} is not one of {', '.join(FULL_GATE_NAMES)}")
    try:
        argv = shlex.split(command)
        if not argv:
            raise ValueError("it is empty")
        identity["argv"] = argv
    except ValueError as error:
        reasons.append(f"command {command!r} does not split into an argv: {error}")
    path_error = _report_path_error(implementation_report)
    if path_error is not None:
        reasons.append(path_error)
        return result
    try:
        report_path = committed_physical_path(
            root, result["head"], implementation_report
        )
        text = blob_at(root, result["head"], report_path).decode("utf-8")
    except (GitReadFailed, LifecyclePathError, RoundEvidenceError, UnicodeDecodeError):
        reasons.append(
            f"implementation report {implementation_report} is not committed at "
            f"{result['head']}"
        )
        return result
    records, errors = full_gate_records(text)
    reasons.extend(
        f"implementation report {implementation_report}: {e}" for e in errors
    )
    measured_records = [r for r in records if r["measured"] == result["measured"]]
    matching = [record for record in measured_records if gate in record["gates"]]
    if not matching and gate in WHOLE_TREE_GATES:
        # One command that is both whole-tree gates runs once, under one name. A
        # record that names this gate itself stays the only one that answers it.
        matching = [r for r in measured_records if r["argv"] == identity["argv"]]
    if not matching:
        reasons.append(
            f"implementation report {implementation_report} records no `{gate}` run "
            f"at {result['measured']}"
        )
        return result
    if len(matching) > 1:
        reasons.append(
            f"implementation report {implementation_report} records {len(matching)} "
            f"`{gate}` runs at {result['measured']}; the reused run is ambiguous"
        )
        return result
    record = identity["record"] = matching[0]
    if record["exit"] != 0:
        reasons.append(
            f"the recorded `{gate}` run at {result['measured']} exited {record['exit']}"
        )
    unproven = set(result["changed_declared_unread"]) - (
        _receipt_exemptions(root, result)
        if result["changed_declared_unread"]
        else set()
    )
    if unproven:
        read = record.get(FULL_GATE_UNREAD_READS)
        if read is None:
            reasons.append(
                f"the recorded `{gate}` run does not say whether it read the documents "
                "the boundary declares unread"
            )
        elif read:
            reasons.append(
                f"the recorded `{gate}` run read {read[0]}, which the boundary declares unread"
            )
    if identity["argv"] is not None and identity["argv"] != record["argv"]:
        reasons.append(
            f"command `{shlex.join(identity['argv'])}` differs from the recorded "
            f"argv `{shlex.join(record['argv'])}`"
        )
    reasons.extend(
        f"recorded argv names {name}, a file outside the repository the record "
        "does not bind"
        for name in _argv_files(root, record["argv"])
        if name not in record["executables"]
    )
    environ: dict[str, str] | None = None
    if environment is not None:
        identity["environment"] = str(environment)
        values, refused = recorded_environment(environment, record)
        if refused:
            reasons.extend(refused)
            return result
        environ = {
            **{name: value for name, value in os.environ.items() if name not in values},
            **{name: value for name, value in values.items() if value is not None},
        }
    identity["mismatches"] = _identity_mismatches(root, record, environ)
    reasons.extend(identity["mismatches"])
    result["reusable"] = not reasons
    return result


def plan_ownership(guide: str, wave: int) -> dict[str, list[str]]:
    """Read ownership from the guide's original agent bullets using the tier reader's grammar."""
    plan = tier.plan_section(guide)
    declared_waves = {
        int(match.group(1))
        for match in re.finditer(
            r"^### Guide execution wave (\d+)\b[^\n]*$", plan, re.M
        )
    }
    integration_waves = {
        int(match.group(1))
        for match in re.finditer(
            r"^### Guide execution wave (\d+)\b[^\n]*— Integration\s*$", plan, re.M
        )
    }
    if wave not in declared_waves:
        raise RoundEvidenceError(
            f"guide has no declared wave {wave}; {next_step(ROUTE_PLAN_ADMISSION)}"
        )
    result: dict[str, list[str]] = {}
    for number, entry in tier._agent_entries_by_wave(plan):
        if number != wave:
            continue
        name = tier.AGENT_NAME.match(entry)
        files = re.search(r" — files: (.*?) — complexity:", entry)
        if name is None or files is None:
            raise RoundEvidenceError(
                f"agent has no mechanical files cell; {next_step(ROUTE_PLAN_ADMISSION)}"
            )
        none = _is_none_field(files.group(1))
        paths = [] if none else re.findall(r"`([^`]+)`", files.group(1))
        if not none and (not paths or re.sub(r"`[^`]+`|[,\s]", "", files.group(1))):
            raise RoundEvidenceError(
                f"files cell must contain exact backticked paths; {next_step(ROUTE_PLAN_ADMISSION)}"
            )
        if any(Path(p).is_absolute() or ".." in Path(p).parts for p in paths):
            raise RoundEvidenceError(
                f"ownership escapes the target repository; {next_step(ROUTE_PLAN_ADMISSION)}"
            )
        result[name.group(1)] = with_test_shards(paths)
    if not result:
        if wave in integration_waves:
            return {}
        raise RoundEvidenceError(
            f"guide execution wave {wave} declares no agent line; {next_step(ROUTE_PLAN_ADMISSION)}"
        )
    return result


def _is_none_field(segment: str) -> bool:
    return segment.strip().strip("`").strip().casefold() == "none"


def _all_plan_ownership(guide: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    for wave, _entry in tier._agent_entries_by_wave(tier.plan_section(guide)):
        for agent, paths in plan_ownership(guide, wave).items():
            result[f"{wave}:{agent}"] = paths
    return result


DIAGNOSIS_SCHEMA = "collect-ownership-diagnosis-v1"
PLAN_ADMISSION_SCHEMA = "guide-plan-admission-v1"
PLAN_OWNERSHIP_OVERLAP_SCHEMA = "guide-plan-ownership-overlap-v1"
CARD_HEADING = re.compile(r"^#{3,4} (IMPL-\d+)\b", re.M)
SCOPE_SECTION = re.compile(r"^#### Scope$(.*?)(?=^#{1,4} |\Z)", re.M | re.S)
SCOPE_FILES = re.compile(r"^- (?:New files|Files):(.*)$", re.M)
FAILURE_ROW = re.compile(r"^\| F-(\d+) \|", re.M)
FAILURE_CELLS = ("guard", "property", "reading")


def outside_ownership(boundaries: Sequence[str], paths: Sequence[str]) -> list[str]:
    """The paths no boundary admits — an exact path, or a `dir/` prefix."""
    return [
        path
        for path in paths
        if not any(
            path == boundary or (boundary.endswith("/") and path.startswith(boundary))
            for boundary in boundaries
        )
    ]


def integration_boundary(
    ownership: Mapping[str, Sequence[str]], declared: Sequence[str] = ()
) -> list[str]:
    """Admit the wave's plan, lifecycle directories and paths declared in the collection."""
    return sorted(
        {path for boundaries in ownership.values() for path in boundaries}
        | set(INTEGRATION_BOUNDARY)
        | {str(path) for path in declared}
    )


def card_sections(guide: str) -> dict[str, str]:
    """Each card's own body, keyed by its normalised id, in the guide's spelling."""
    headings = list(CARD_HEADING.finditer(guide))
    return {
        tier.normalise_card(heading.group(1)): guide[
            heading.end() : (
                headings[index + 1].start() if index + 1 < len(headings) else len(guide)
            )
        ]
        for index, heading in enumerate(headings)
    }


def with_test_shards(paths: Sequence[str]) -> list[str]:
    """Expand each test module with its existing _2 shard, preserving order."""
    owned: list[str] = []
    for path in paths:
        if path not in owned:
            owned.append(path)
        module = re.fullmatch(r"tests/([^/]+)\.py", path)
        if module is not None and not module.group(1).endswith("_2"):
            shard = f"tests/{module.group(1)}_2.py"
            if shard not in owned:
                owned.append(shard)
    return owned


def card_declared_paths(body: str) -> list[str]:
    """The exact paths one card's own `#### Scope` names under Files and New files."""
    scope = SCOPE_SECTION.search(body)
    if scope is None:
        return []
    paths: list[str] = []
    for line in SCOPE_FILES.findall(scope.group(1)):
        for path in re.findall(r"`([^`]+)`", line):
            if path not in paths:
                paths.append(path)
    return paths


def card_scope_paths(body: str) -> list[str]:
    """The paths one card owns: its declared Scope plus a named test module's `_2` shard.

    Ownership, never a requirement: a reader that needs every path the guide
    names to appear somewhere reads `card_declared_paths` instead.
    """
    return with_test_shards(card_declared_paths(body))


UNADMITTED_WRITER_DEVIATION_LINE = re.compile(
    r"^unadmitted-writer: (?P<card>IMPL-\d+) — launch not admitted; decision `"
    r"(?P<decision>docs/(?:plumbrule/)?audits/operator-decisions-[A-Za-z0-9_.-]+\.md#[A-Za-z0-9_.-]+)`; "
    r"commits `(?P<commits>[0-9a-f]{40}(?:`, `[0-9a-f]{40})*)`; "
    r"native record (?:(?P<native_record_none>none)|`(?P<native_record>[0-9a-f]{64})`); "
    r"tier unknown; model unknown; effort unknown; cost unknown$"
)
_UNADMITTED_DECISION_REGISTER = re.compile(
    r"docs/(?:plumbrule/)?audits/operator-decisions-[^/]+\.md\Z"
)


def unadmitted_writer_deviations(report_text: str) -> list[dict[str, Any]]:
    """Read only complete deviation lines, not prose that happens to mention them."""
    deviations = []
    for raw_line in report_text.splitlines():
        line = raw_line.strip()
        line = re.sub(r"^(?:[-*+]\s+|\d+\.\s+)", "", line)
        match = UNADMITTED_WRITER_DEVIATION_LINE.fullmatch(line)
        if match is None:
            continue
        row = match.groupdict()
        deviations.append(
            {
                "card": row["card"],
                "decision": row["decision"],
                "commits": re.findall(r"[0-9a-f]{40}", row["commits"]),
                "native_record": row["native_record"] or "none",
                "line": line,
            }
        )
    return deviations


def _unadmitted_writer_act(root: Path, reference: str) -> dict[str, Any]:
    """Read one approved act from the exact committed operator register."""
    from tools import delegated_routing

    path_text, separator, identifier = reference.partition("#")
    if (
        not separator
        or not identifier
        or not _UNADMITTED_DECISION_REGISTER.fullmatch(path_text)
    ):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: expected docs/audits/operator-decisions-*.md#Decision; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    try:
        head = git(root, "rev-parse", "HEAD").decode().strip()
        committed_path = committed_physical_path(root, head, path_text)
        register_path = physical_path(root, path_text)
        register_source = root / register_path
        register = register_source.resolve()
        if not register.is_relative_to(root.resolve()) or register_source.is_symlink():
            raise ValueError("decision register escapes the capture root")
        committed = blob_at(root, head, committed_path)
        if (
            not register.is_file()
            or read_artifact_bytes(root, register_path) != committed
        ):
            raise ValueError("decision register working bytes differ from HEAD")
        row = delegated_routing._decision_row(
            root, reference, {"Guide", "Cards", "Commits"}
        )
        if row["Decision"] != identifier:
            raise ValueError("decision row identity differs")
        guide_path, guide_text = _committed_guide(root, row["Guide"])
    except (GitReadFailed, OSError, KeyError, ValueError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: {detail}; {next_step(route)}"
        ) from error

    card_values = [value.strip().strip("`") for value in row["Cards"].split(",")]
    if not card_values or any(
        not re.fullmatch(r"IMPL-\d+", value) for value in card_values
    ):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: Cards must name exact IMPL ids; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    cards = [tier.normalise_card(value) for value in card_values]
    if len(cards) != len(set(cards)):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: Cards contains a duplicate id; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    commits = [value.strip().strip("`") for value in row["Commits"].split(",")]
    if not commits or any(not FULL_SHA.fullmatch(value) for value in commits):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: Commits must contain full lowercase commit SHAs; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    if len(commits) != len(set(commits)):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: Commits contains a duplicate SHA; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    for commit in commits:
        try:
            if git(root, "cat-file", "-t", commit).decode().strip() != "commit":
                raise ValueError(f"{commit} does not resolve to a commit")
        except (OSError, ValueError, RoundEvidenceError) as error:
            detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
            raise RoundEvidenceError(
                f"UNADMITTED_WRITER_ACT: Commits SHA {commit} is unresolvable: {detail}; {next_step(route)}"
            ) from error

    adopted_paths: list[dict[str, str]] = []
    adopted_cell = row.get("Adopted paths", "").strip()
    if adopted_cell:
        seen: set[str] = set()
        for entry in adopted_cell.split("; "):
            path, separator, reason = entry.partition("=")
            path = path.strip().strip("`")
            reason = reason.strip()
            parsed = PurePosixPath(path)
            if (
                not separator
                or not path
                or not reason
                or parsed.is_absolute()
                or any(part in {"", ".", ".."} for part in parsed.parts)
                or "|" in path
                or "`" in reason
            ):
                raise RoundEvidenceError(
                    f"UNADMITTED_WRITER_ACT: Adopted paths must be path=reason entries; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
                )
            if path in seen:
                raise RoundEvidenceError(
                    f"UNADMITTED_WRITER_ACT: Adopted paths repeats {path!r}; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
                )
            seen.add(path)
            adopted_paths.append({"path": path, "reason": reason})
    return {
        "decision": reference,
        "register": path_text,
        "guide": row["Guide"],
        "guide_path": guide_path,
        "guide_text": guide_text,
        "cards": cards,
        "commits": commits,
        "adopted_paths": adopted_paths,
    }


def _committed_guide(root: Path, value: str) -> tuple[str, str]:
    from tools import round_close

    path, text = round_close._committed_text(root, value)
    if not re.search(r"^#{3,4} IMPL-\d+\b", text, re.MULTILINE):
        raise ValueError(f"Guide cell names no committed implementation guide: {value}")
    return path, text


@lru_cache(maxsize=256)
def _unadmitted_register_blob(root_path: str, head: str, path: str) -> bytes:
    root = Path(root_path)
    try:
        physical = committed_physical_path(root, head, path)
        return blob_at(root, head, physical)
    except GitReadFailed as error:
        raise RoundEvidenceError(f"Git show refused: {error.detail}") from error
    except LifecyclePathError as error:
        raise RoundEvidenceError(str(error)) from error


@lru_cache(maxsize=256)
def _unadmitted_register_rows(blob: bytes) -> tuple[dict[str, str], ...]:
    tokens = MarkdownIt("commonmark").enable("table").parse(blob.decode("utf-8"))
    headers: list[str] = []
    cells: list[str] = []
    in_header = False
    rows: list[dict[str, str]] = []
    for token in tokens:
        if token.type == "table_open":
            headers = []
        elif token.type == "thead_open":
            in_header = True
        elif token.type == "thead_close":
            in_header = False
        elif token.type == "tr_open":
            cells = []
        elif token.type == "inline":
            cells.append(token.content.strip().strip("`"))
        elif token.type == "tr_close" and not in_header:
            if len(headers) == len(cells) and {
                "Decision",
                "Guide",
                "Cards",
                "Commits",
            } <= set(headers):
                rows.append(dict(zip(headers, cells, strict=True)))
        elif token.type == "tr_close":
            headers = cells
    return tuple(rows)


def unadmitted_writer_acts(
    root: Path, *, guide: str | None = None
) -> list[dict[str, Any]]:
    """Read approved committed acts, optionally limited to one named guide."""
    from tools import round_close

    head = git(root, "rev-parse", "HEAD").decode().strip()
    paths = (
        git(
            root,
            "ls-tree",
            "-rz",
            "--name-only",
            head,
            "--",
            "docs/audits",
            "docs/plumbrule/audits",
        )
        .decode("utf-8")
        .split("\0")
    )
    acts: list[dict[str, Any]] = []
    for path in paths:
        if not path or _UNADMITTED_DECISION_REGISTER.fullmatch(path) is None:
            continue
        register = root / path
        try:
            committed = _unadmitted_register_blob(str(root.resolve()), head, path)
            if register.is_symlink() or register.read_bytes() != committed:
                continue
            rows = _unadmitted_register_rows(committed)
        except (OSError, UnicodeError, RoundEvidenceError):
            continue
        for row in rows:
            identifier = row.get("Decision", "")
            if not identifier or (
                guide is not None
                and round_close.canonical_ref(row.get("Guide", ""))
                != round_close.canonical_ref(guide)
            ):
                continue
            try:
                acts.append(_unadmitted_writer_act(root, f"{path}#{identifier}"))
            except RoundEvidenceError:
                continue
    return acts


def ownership_diagnosis(
    guide: str, wave: int, owner: str | None, agent: str | None, outside: Sequence[str]
) -> dict[str, Any]:
    """Name the writer, unadmitted paths, source cards and smallest qualifying correction."""
    named = agent if agent is not None else "an agent line"
    bodies = card_sections(guide)
    plan = {
        agent_.name: agent_ for agent_ in tier.read_plan(guide) if agent_.wave == wave
    }
    carried = (
        [tier.normalise_card(card) for card in plan[agent].cards]
        if agent in plan
        else []
    )
    repairs: list[dict[str, Any]] = []
    edits: list[str] = []
    for path in outside:
        naming = [card for card in carried if path in bodies.get(card, "")]
        scope = (
            f"{', '.join(naming)}'s `#### Scope`"
            if naming
            else "the `#### Scope` of the card whose instruction requires it"
        )
        flags = (
            f"pass --integration-path {path} and --integration-repair "
            f"{path}=<reason> to close or close-round"
        )
        edits.append(
            f"{flags}; the guide stays unchanged"
            if agent is None
            else f"add `{path}` to {named}'s files cell in the execution plan and to {scope}"
            + ("" if owner is None else f"; a committed guide instead: {flags}")
        )
        repairs.append(
            {"path": path, "cards_naming_it": naming, "minimal_edit": edits[-1]}
        )
    reading = "; ".join(edits)
    return {
        "schema": DIAGNOSIS_SCHEMA,
        "guard": f"tools/round_evidence.py, the guide-ownership check for {named}",
        "property": (
            "that every delivered byte was produced by a writer an agent line admits"
        ),
        "reading": (
            f"paths no agent line admits: {sorted(outside)}. "
            f"The minimal edit that would admit them: {reading}"
        ),
        "wave": wave,
        "writer": owner,
        "agent": agent,
        "unadmitted_paths": list(outside),
        "repairs": repairs,
    }


def plan_admission(
    guide: str, wave: int, cards: Sequence[str] | None = None
) -> dict[str, Any]:
    """Dry-run collection against the wave plan without launching writers."""
    planned = [agent for agent in tier.read_plan(guide) if agent.wave == wave]
    launched = wave_card_subset(planned, cards, wave)
    ownership = plan_ownership(guide, wave)
    bodies = card_sections(guide)
    refusals = []
    for agent in planned:
        if not agent.cards or agent.assigned_tier is None:
            reason = f"wave {wave}: {agent.name}'s plan line reads cards {list(agent.cards)} and tier {agent.assigned_tier!r}, which prepare and declare refuse; name only `IMPL-a, IMPL-b` between the bold name's `** — ` and the next ` — ` (nothing after the last card) and one tier outside parentheses after `reasoning:` while the guide is editable"
            raise RoundEvidenceError(f"{reason}; {next_step(ROUTE_PLAN_ADMISSION)}")
        required: list[str] = []
        for card in agent.cards:
            # Required: the paths the Scope names. A derived `_2` shard is owned,
            # never required, and the agent line owns it with its module.
            for path in card_declared_paths(bodies.get(tier.normalise_card(card), "")):
                if path not in required:
                    required.append(path)
        outside = outside_ownership(ownership.get(agent.name, []), required)
        if outside:
            refusals.append(ownership_diagnosis(guide, wave, None, agent.name, outside))
    for offset, left in enumerate(launched):
        left_paths = ownership.get(left.name, [])
        for right in launched[offset + 1 :]:
            right_paths = ownership.get(right.name, [])
            shared_paths = shared_ownership(left_paths, right_paths)
            if shared_paths:
                shared = sorted(shared_paths)
                reading = (
                    f"wave {wave}: {left.name} and {right.name} both claim {shared}. "
                    "One wave's agents need disjoint owned paths: put those cards in "
                    "one agent or in ordered waves while the guide is editable; a "
                    "committed guide runs each agent as its own --cards run"
                )
                refusals.append(
                    {
                        "schema": PLAN_OWNERSHIP_OVERLAP_SCHEMA,
                        "guard": "tools/round_evidence.py, the guide plan ownership check",
                        "property": "agents in one wave have disjoint owned paths",
                        "reading": reading,
                        "wave": wave,
                        "agents": [left.name, right.name],
                        "shared_paths": shared,
                    }
                )
    return {
        "schema": PLAN_ADMISSION_SCHEMA,
        "wave": wave,
        "agents": sorted(ownership),
        "refusals": refusals,
    }


def shared_ownership(left: Sequence[str], right: Sequence[str]) -> set[str]:
    return (set(left) - set(outside_ownership(right, left))) | (
        set(right) - set(outside_ownership(left, right))
    )


def remaining_wave_admissions(guide: str, wave: int) -> dict[str, Any]:
    """Dry-run ``plan_admission`` for every planned wave after *wave* (OP-03).

    Records each remaining wave's admission result so a close surfaces later-wave
    ownership/overlap defects before ``prepare`` reserves. When no wave follows,
    records an empty result list with an explicit ``note``.
    """
    try:
        plan = tier.plan_section(guide)
        later_waves = sorted(
            {
                number
                for number, _entry in tier._agent_entries_by_wave(plan)
                if number > wave
            }
        )
    except (RoundEvidenceError, tier.TierHonouringError) as error:
        return {
            "remaining_waves": [],
            "results": [],
            "refusals": [{"wave": wave, "reading": str(error)}],
            "note": f"unable to read remaining waves after wave {wave}",
        }
    if not later_waves:
        return {
            "remaining_waves": [],
            "results": [],
            "refusals": [],
            "note": f"no remaining waves after wave {wave}",
        }
    results: list[dict[str, Any]] = []
    refusals: list[dict[str, Any]] = []
    for later in later_waves:
        try:
            outcome = plan_admission(guide, later)
        except (RoundEvidenceError, tier.TierHonouringError) as error:
            entry = {
                "wave": later,
                "status": "refused",
                "agents": [],
                "refusals": [{"wave": later, "reading": str(error)}],
            }
            results.append(entry)
            refusals.append({"wave": later, "reading": str(error)})
            continue
        wave_refusals = list(outcome.get("refusals", ()))
        results.append(
            {
                "wave": later,
                "status": "refused" if wave_refusals else "ok",
                "agents": list(outcome.get("agents", ())),
                "refusals": wave_refusals,
            }
        )
        refusals.extend({"wave": later, **dict(refusal)} for refusal in wave_refusals)
    return {
        "remaining_waves": later_waves,
        "results": results,
        "refusals": refusals,
        "note": None,
    }


def measurement_correction_errors(root: Path, guide_path: str, guide: str) -> list[str]:
    """Bind inherited reader changes to exact, already verified correction cards.

    This is a plan read, not a verdict or a second lifecycle graph. The ordinary
    guard owns identities/outcomes; independent verification still judges whether
    the adopted reader preserves the unchanged source requirement.
    """
    from tools.report_preflight import _field, _guard, _visible, admission_payload
    from tools.protected_runtime_record import validate_record_bytes

    guard = _guard()
    lines = _visible(guide)
    heading = "## Measurement corrections"
    if heading not in lines:
        return []
    errors: list[str] = []
    header = [
        "Source",
        "Original card",
        "Adjudication",
        "Correction card",
        "Verification",
        "Rejected reading",
        "Adopted reading",
    ]
    rows = [guard._cells(line) for line in guard._section(lines, heading)]
    rows = [row for row in rows if row]
    if lines.count(heading) != 1 or not rows or rows[0] != header:
        return ["Measurement corrections needs the exact seven-column header"]
    source_cards = guard.Artifact(guide_path)
    guard._parse_cards(lines, source_cards)
    retained = {source for card in source_cards.cards for source in card.sources}
    canonical = canonical_ref
    loaded: dict[str, tuple[Any, str]] = {}

    def artifact(path: str) -> tuple[Any, str]:
        if (
            Path(path).is_absolute()
            or ".." in Path(path).parts
            or "\\" in path
            or not path.endswith(".md")
        ):
            raise RoundEvidenceError(
                f"not an exact repository-relative artifact: {path}"
            )
        if path not in loaded:
            # A cited path is an identity under either root; `artifact_file` reads
            # its one contained file, and the guard refuses a symlinked artifact
            # (`docs/audits/pragmatic-review-report-v149.md#CR-01`).
            from tools.round_close import RoundCloseError, _committed_text

            try:
                physical, content = _committed_text(root, path)
            except RoundCloseError as error:
                raise RoundEvidenceError(
                    f"correction evidence is not committed unchanged: {path}: {error}"
                ) from error
            target = root / physical
            defects: list[str] = []
            parsed = guard.parse_artifact(root, target, defects)
            if defects or parsed.errors:
                raise RoundEvidenceError("; ".join(defects + parsed.errors))
            loaded[path] = (parsed, content)
        return loaded[path]

    def card(ref: str) -> tuple[Any, str]:
        refs = guard._extract_refs(ref)
        if len(refs) != 1 or not guard.CARD_ID.fullmatch(ref.rpartition("#")[2]):
            raise RoundEvidenceError(f"not an exact correction card ref: {ref}")
        path, _, identifier = ref.rpartition("#")
        parsed, content = artifact(path)
        key = f"{canonical(path)}#{identifier}"
        cards = [item for item in parsed.cards if item.key == key]
        if len(cards) != 1:
            raise RoundEvidenceError(f"correction card does not resolve: {ref}")
        return cards[0], re.split(
            r"^## ",
            card_sections("\n".join(_visible(content)))[
                tier.normalise_card(identifier)
            ],
            maxsplit=1,
            flags=re.M,
        )[0]

    seen: set[tuple[str, str]] = set()
    count = 0
    for cells in rows[1:]:
        if all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            continue
        count += 1
        if len(cells) != len(header) or any(not cell.strip("` ") for cell in cells):
            errors.append("Measurement corrections needs seven nonempty cells per row")
            continue
        source, original, adjudication, correction, verification, rejected, adopted = [
            cell.strip("` ") for cell in cells
        ]
        try:
            refs = guard._extract_refs(source)
            if len(refs) != 1 or not guard.FINDING_ID.fullmatch(
                source.rpartition("#")[2]
            ):
                raise RoundEvidenceError(f"not an exact unchanged source ref: {source}")
            source_ref = refs[0]
            source_artifact, _ = artifact(source.rpartition("#")[0])
            original_card, original_body = card(original)
            correction_card, correction_body = card(correction)
            report, report_text = artifact(verification)
            if source.rpartition("#")[2] not in source_artifact.findings:
                raise RoundEvidenceError(f"unchanged source does not resolve: {source}")
            if source_ref not in original_card.sources or source_ref not in retained:
                raise RoundEvidenceError(
                    f"unchanged source is not retained by original and successor: {source}"
                )
            adjudication_refs = guard._extract_refs(adjudication)
            if (
                len(adjudication_refs) != 1
                or adjudication_refs[0] not in correction_card.sources
            ):
                raise RoundEvidenceError(
                    "correction card must cite the exact adjudication finding"
                )
            adjudication_path, _, adjudication_id = adjudication.rpartition("#")
            adjudication_artifact, adjudication_text = artifact(adjudication_path)
            if (
                not adjudication_id.startswith("IV-")
                or adjudication_id not in adjudication_artifact.findings
            ):
                raise RoundEvidenceError(
                    "measurement adjudication must resolve to an independent IV finding"
                )
            adjudication_lines = _visible(adjudication_text)
            finding_rows = [
                guard._cells(line)
                for line in guard._finding_sections(adjudication_lines)
                if guard._cells(line)[:1] == [adjudication_id]
            ]
            row_text = " ".join(finding_rows[0])
            if source_ref not in guard._extract_refs(row_text):
                # Legacy reports name OP IDs against their Source reports tuple.
                # Resolve this one finite binding; never search unrelated history.
                from tools.reader_adjudications import bound_source_reports

                matching = []
                for path in bound_source_reports(adjudication_lines, root=root):
                    candidate, _ = artifact(path)
                    if source.rpartition("#")[2] in candidate.findings:
                        matching.append(path)
                if matching != [source_ref.rpartition("#")[0]] or source.rpartition(
                    "#"
                )[2] not in guard._bare_ids(row_text):
                    raise RoundEvidenceError(
                        "adjudication does not bind the unchanged source requirement"
                    )
            pair = (source_ref, original_card.key)
            if pair in seen:
                raise RoundEvidenceError(
                    f"competing measurement corrections for {original}"
                )
            seen.add(pair)
            if canonical(verification) in {
                canonical(guide_path),
                correction_card.key.rpartition("#")[0],
            }:
                raise RoundEvidenceError(
                    "a planner or correction guide cannot adjudicate itself"
                )
            if report.verifications.get(correction_card.key) != "verified":
                raise RoundEvidenceError(
                    f"correction lacks an independent verified outcome: {correction}"
                )
            for independent_path, independent_text in (
                (adjudication_path, adjudication_text),
                (verification, report_text),
            ):
                payload, defects = admission_payload(
                    independent_text, allow_legacy_prose=True
                )
                moment = guard._section(
                    _visible(independent_text), "## Verification moment"
                )
                commit = _field(moment, "Commit")
                matched = re.match(r"`?([0-9a-f]{40})(?:`|\s|$)", commit or "")
                if matched is None:
                    defects.append(
                        "independent correction has no exact verification Commit"
                    )
                if payload is not None:
                    # Both are committed unchanged at HEAD (``artifact``): an
                    # earlier independent admission, read as committed history.
                    defects.extend(
                        validate_record_bytes(
                            payload,
                            admitted_head=matched[1] if matched else None,
                            root=root,
                            committed=CommittedReport(
                                path=independent_path,
                                data=independent_text.encode("utf-8"),
                            ),
                        )
                    )
                if defects:
                    raise RoundEvidenceError(
                        "independent correction admission: " + "; ".join(defects)
                    )

            def flat(text: str) -> str:
                return re.sub(r"\s+", " ", text).strip()

            if flat(rejected) not in flat(original_body) or flat(adopted) not in flat(
                correction_body
            ):
                raise RoundEvidenceError(
                    "rejected/adopted reading must quote the original/verified correction card respectively"
                )
            if flat(rejected) == flat(adopted):
                raise RoundEvidenceError(
                    "measurement correction must identify the changed reading"
                )
        except (RoundEvidenceError, OSError, UnicodeError, KeyError) as error:
            errors.append(f"Measurement correction {count}: {error}")
    if not count:
        errors.append("Measurement corrections has no correction rows")
    return errors


def repair_measurement_corrections(
    root: Path,
    guide_path: str,
    verification_path: str,
    supplement_path: str,
    *,
    recheck_readers: bool = True,
) -> tuple[dict[str, str], ...]:
    """Read an immutable permission supplement; never import a card verdict.

    The admitted IV supplies the entire change instruction. A performer cannot
    choose a narrower quotation which omits a surviving product requirement.
    """
    from tools.report_preflight import _field, _guard, _visible, admission_payload
    from tools.protected_runtime_record import validate_record_bytes

    guard = _guard()
    canonical = canonical_ref
    loaded: dict[str, tuple[Any, str]] = {}
    physical_paths: dict[str, PhysicalPath] = {}

    def artifact(path: str) -> tuple[Any, str]:
        if (
            not isinstance(path, str)
            or Path(path).is_absolute()
            or ".." in Path(path).parts
            or "\\" in path
            or not path.endswith(".md")
        ):
            raise RoundEvidenceError(
                f"measurement repair needs an exact artifact: {path}; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if path not in loaded:
            from tools.round_close import RoundCloseError, _committed_text

            try:
                actual, content = _committed_text(root, path)
            except RoundCloseError as error:
                detail, route = untail(error, ROUTE_MEASUREMENT_REPAIR)
                raise RoundEvidenceError(
                    f"measurement repair evidence is not committed unchanged: {path}: {detail}; {next_step(route)}"
                ) from error
            physical = physical_path(root, actual)
            target = root / physical
            additions = (
                git(root, "log", "--diff-filter=A", "--format=%H", "--", physical)
                .decode()
                .splitlines()
            )
            try:
                original_path = (
                    committed_physical_path(root, additions[-1], physical)
                    if additions
                    else None
                )
                original = (
                    blob_at(root, additions[-1], original_path).decode("utf-8")
                    if original_path is not None
                    else None
                )
            except (GitReadFailed, LifecyclePathError) as error:
                raise RoundEvidenceError(
                    f"measurement repair immutable artifact was rewritten: {path}; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
                ) from error
            if not additions or original != content:
                raise RoundEvidenceError(
                    f"measurement repair immutable artifact was rewritten: {path}; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
                )
            defects: list[str] = []
            parsed = guard.parse_artifact(root, target, defects)
            if defects or parsed.errors:
                raise RoundEvidenceError(
                    "; ".join(defects + parsed.errors)
                    + "; "
                    + next_step(ROUTE_MEASUREMENT_REPAIR)
                )
            loaded[path] = parsed, content
            physical_paths[content] = physical
        return loaded[path]

    def committed(text: str) -> CommittedReport | None:
        # Every text here was read through ``artifact``: an earlier independent
        # admission is committed history, and Git re-derives that identity.
        physical = physical_paths.get(text)
        if physical is None:
            return None
        return CommittedReport(path=physical, data=text.encode("utf-8"))

    guide, _ = artifact(guide_path)
    report, report_text = artifact(verification_path)
    _, supplement = artifact(supplement_path)
    if canonical(supplement_path) in {
        canonical(guide_path),
        canonical(verification_path),
    }:
        raise RoundEvidenceError(
            f"measurement repair needs a new supplement, never a history edit; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
        )

    validated_independent: set[str] = set()

    def independent(text: str, expected_guide: str = guide_path) -> None:
        if text in validated_independent:
            return
        payload, defects = admission_payload(text, allow_legacy_prose=True)
        moment = guard._section(_visible(text), "## Verification moment")
        declared_guide = (_field(moment, "Impl guide") or "").strip("` ")
        if canonical(declared_guide) != canonical(expected_guide):
            raise RoundEvidenceError(
                f"measurement repair IV report belongs to another guide; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        commit = _field(moment, "Commit") or ""
        matched = re.match(r"`?([0-9a-f]{40})(?:`|\s|$)", commit)
        if matched is None:
            defects.append("independent IV has no exact verification Commit")
        if payload is not None:
            defects.extend(
                validate_record_bytes(
                    payload,
                    admitted_head=matched[1] if matched else None,
                    root=root,
                    committed=committed(text),
                )
            )
        if defects:
            raise RoundEvidenceError(
                "independent measurement adjudication admission: "
                + "; ".join(defects)
                + "; "
                + next_step(ROUTE_MEASUREMENT_REPAIR)
            )
        validated_independent.add(text)

    independent(report_text)
    lines = _visible(supplement)
    heading = "## Repair measurement corrections"
    header = ["Source", "Card", "Adjudication", "Reader scope", "Preserved acceptance"]
    rows = [guard._cells(line) for line in guard._section(lines, heading)]
    rows = [
        row
        for row in rows
        if row and not all(re.fullmatch(r":?-+:?", cell) for cell in row)
    ]
    historical_heading = "## Historical measurement corrections"
    if not rows and historical_heading in lines:
        rows = [header]
    elif lines.count(heading) != 1 or not rows or rows[0] != header or len(rows) < 2:
        raise RoundEvidenceError(
            f"Repair measurement corrections needs the exact five-column table; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
        )
    from tools.reader_adjudications import (
        ReaderAdjudicationError,
        read_reader_adjudications,
    )

    try:
        adjudications = read_reader_adjudications(
            report_text,
            artifact_path=verification_path,
            root=root,
            loader=lambda path: artifact(path)[0],
            allow_legacy=True,
        )
    except ReaderAdjudicationError as error:
        detail, route = untail(error, ROUTE_MEASUREMENT_REPAIR)
        raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
    adjudicated_reports = {canonical(verification_path): adjudications}
    identity_reports = {report.ref_path: report}
    predecessor = report.previous_verification
    while predecessor and predecessor not in identity_reports:
        prior, _ = artifact(predecessor)
        identity_reports[prior.ref_path] = prior
        predecessor = prior.previous_verification
    aliases, identity_errors = guard.finding_identity_aliases(
        list(identity_reports.values())
    )
    if identity_errors:
        raise RoundEvidenceError(
            "; ".join(identity_errors) + "; " + next_step(ROUTE_MEASUREMENT_REPAIR)
        )
    result: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for row in rows[1:]:
        if len(row) != len(header):
            raise RoundEvidenceError(
                f"measurement repair table has a malformed row; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        source, card, adjudication = (cell.strip("` ") for cell in row[:3])
        reader_scope, preserved = row[3:]
        refs = [guard._extract_refs(value) for value in (source, card, adjudication)]
        if any(len(values) != 1 for values in refs):
            raise RoundEvidenceError(
                f"measurement repair requires exact source, card and IV refs; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        source, card, adjudication = (values[0] for values in refs)
        if preserved != "source requirement; at_target; all other acceptance conjuncts":
            raise RoundEvidenceError(
                f"measurement repair cannot weaken product acceptance; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        iv_id = adjudication.rpartition("#")[2]
        if adjudication.rpartition("#")[0] == canonical(verification_path):
            finding = adjudications.get(iv_id)
        elif aliases.get(adjudication, adjudication) in report.carried_ivs:
            identity = aliases.get(adjudication, adjudication)
            # The current head carries identity, not stale recommendation bytes.
            # Its exact predecessor chain preserves newer independent caveats on
            # historical copies; the performer cannot select an earlier reading.
            latest = next(
                (
                    f"{prior.ref_path}#{identifier}"
                    for prior in identity_reports.values()
                    for identifier in prior.findings
                    if aliases.get(
                        f"{prior.ref_path}#{identifier}",
                        f"{prior.ref_path}#{identifier}",
                    )
                    == identity
                ),
                None,
            )
            if latest is None:
                raise RoundEvidenceError(
                    f"carried reader has no adjudication in its exact chain; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
                )
            adjudication = latest
            origin_path, _, iv_id = adjudication.rpartition("#")
            _, origin_text = artifact(origin_path)
            independent(origin_text)
            origin = canonical(origin_path)
            try:
                if origin not in adjudicated_reports:
                    adjudicated_reports[origin] = read_reader_adjudications(
                        origin_text,
                        artifact_path=origin_path,
                        root=root,
                        loader=lambda path: artifact(path)[0],
                        allow_legacy=True,
                    )
                finding = adjudicated_reports[origin].get(iv_id)
            except ReaderAdjudicationError as error:
                detail, route = untail(error, ROUTE_MEASUREMENT_REPAIR)
                raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
            if finding is not None and report.carried_ivs[identity] != frozenset(
                {finding["card"]}
            ):
                raise RoundEvidenceError(
                    f"carried reader adjudication changed its exact card; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
                )
        else:
            raise RoundEvidenceError(
                f"measurement repair requires the exact independent IV head or its original carried IV; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if finding is None:
            raise RoundEvidenceError(
                f"measurement repair requires an independent probe-defect IV; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if finding["card"] != card:
            raise RoundEvidenceError(
                f"measurement repair card is not the IV's exact guide card; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if source != finding["source"]:
            raise RoundEvidenceError(
                f"measurement repair source is not the adjudicated requirement; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if reader_scope != finding["reader_scope"]:
            raise RoundEvidenceError(
                f"measurement repair reader scope differs from independent IV; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        if (source, card) in seen:
            raise RoundEvidenceError(
                f"competing measurement repairs for one card/source; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        seen.add((source, card))
        result.append(
            {
                "supplement": canonical(supplement_path),
                "source": source,
                "card": card,
                "adjudication": adjudication,
                "verification_head": canonical(verification_path),
                "finding_identity": aliases.get(adjudication, adjudication),
                "reader_scope": reader_scope,
                "adopted_reading": finding["adopted_reading"],
                "preserved_acceptance": preserved,
            }
        )
    from tools.reader_dependencies import bind_dependencies
    from tools.reader_adjudications import (
        historical_measurement_corrections,
        validate_historical_attestation,
    )
    from tools.round_close import _committed_text

    try:
        historical = historical_measurement_corrections(
            supplement,
            supplement_path=supplement_path,
            guide_path=guide_path,
            verification_path=verification_path,
            root=root,
            artifact=artifact,
            independent=independent,
            goal_text_loader=lambda path: _committed_text(root.resolve(), path)[1],
            fresh_attestation=lambda text, subject: validate_historical_attestation(
                root,
                text,
                subject,
                recheck_readers=recheck_readers,
                committed_report=committed(text),
            ),
        )
        return (
            bind_dependencies(
                supplement,
                report_text,
                verification_path,
                guide,
                result,
                loader=artifact,
            )
            + historical
        )
    except RoundEvidenceError:
        raise
    except ValueError as error:
        detail, route = untail(error, ROUTE_MEASUREMENT_REPAIR)
        raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error


#: Why an adjudicated reader inside a lifecycle artifact reaches no writer.
IMMUTABLE_READER_RULE = (
    "never projected into a writer's scope: the reader lies inside an immutable "
    "lifecycle artifact, so the IV's full Recommendation (adopted_reading) is the "
    "correction the independent verifier applies from the supplement"
)


READER_FILE = re.compile(r"`([^`]+?)(?:::|`)")


def reader_file(reader_scope: str) -> str:
    """The exact repository-relative file an adjudicated reader scope begins with."""
    reader = READER_FILE.match(reader_scope)
    if reader is None:
        raise RoundEvidenceError(
            f"adjudicated reader scope must begin with one exact backticked file; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
        )
    path = reader[1]
    if Path(path).is_absolute() or ".." in Path(path).parts or not Path(path).suffix:
        raise RoundEvidenceError(
            f"adjudicated reader file is not repository-relative; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
        )
    return path


def immutable_reader(correction: Mapping[str, str]) -> str | None:
    """Recognize lifecycle readers whose committed bytes require a correction supplement."""
    reader = READER_FILE.match(correction["reader_scope"])
    path = PurePosixPath(reader[1]).as_posix() if reader is not None else ""
    return path if lifecycle_record(path) else None


def immutable_readers(corrections: Sequence[Mapping[str, str]]) -> list[dict[str, str]]:
    """Each admitted in-artifact reader, named before any writer runs."""
    named = {
        (correction["adjudication"], correction["card"], path): None
        for correction in corrections
        if (path := immutable_reader(correction)) is not None
    }
    return [
        {
            "adjudication": adjudication,
            "card": card,
            "reader": path,
            "rule": IMMUTABLE_READER_RULE,
        }
        for adjudication, card, path in named
    ]


def effective_repair_guide(guide: str, corrections: Sequence[Mapping[str, str]]) -> str:
    """Project exact IV reader-file ownership into agent lines, without rewriting a guide.

    An in-artifact reader (`immutable_reader`) is projected nowhere: the IV's
    full Recommendation is its correction, applied by the verifier.
    """
    result = guide
    for correction in corrections:
        if immutable_reader(correction) is not None:
            continue
        card = tier.normalise_card(
            correction.get("dependency_card", correction["card"]).rpartition("#")[2]
        )
        path = reader_file(correction["reader_scope"])
        owners = [
            agent
            for agent in tier.read_plan(guide)
            if (
                agent.name == correction["execution_owner"]
                if correction.get("historical_closure")
                else card in {tier.normalise_card(c) for c in agent.cards}
            )
        ]
        if len(owners) != 1:
            raise RoundEvidenceError(
                f"measurement repair needs one planned owner for {card}; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        entry = re.search(
            rf"^- \*\*{re.escape(owners[0].name)}\b.*?(?=^- \*\*Agent|^##|\Z)",
            result,
            re.M | re.S,
        )
        if entry is None:
            raise RoundEvidenceError(
                f"measurement repair owner has no agent entry; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )

        def append_reader(found: re.Match[str], reader_path: str = path) -> str:
            if _is_none_field(found[1].partition(":")[2]):
                return found[1].partition(":")[0] + f": `{reader_path}`" + found[2]
            return found[1] + f", `{reader_path}`" + found[2]

        amended, count = re.subn(
            r"( — files: .*?)( — complexity:)",
            append_reader,
            entry[0],
            count=1,
            flags=re.S,
        )
        if not count:
            raise RoundEvidenceError(
                f"measurement repair owner has no mechanical files cell; {next_step(ROUTE_MEASUREMENT_REPAIR)}"
            )
        result = result[: entry.start()] + amended + result[entry.end() :]
    return result


def is_repair_feedback(guide: str, verification: str | None) -> bool:
    from tools.round_close import source_field

    if not verification or verification == "none":
        return False
    return canonical_ref(verification) not in {
        canonical_ref(ref.partition("#")[0]) for ref in source_field(guide)
    }


def repair_wave_plan(
    guide: str, wave: int, cards: Sequence[str] | None, verification: str | None
) -> str:
    """Read selected writers in one repair wave without changing the guide."""
    from tools import wave_driver

    if not cards or wave < 1 or not is_repair_feedback(guide, verification):
        return guide
    plan = tier.read_plan(wave_driver.plan_reading_text(guide))
    selected = wave_card_subset(plan, cards, wave)
    if all(agent.wave == wave for agent in selected):
        return guide

    section = wave_driver.plan_section(guide)
    entries = {
        " ".join(label[1].split()): entry
        for _, entry in tier._agent_entries_by_wave(section)
        if (label := tier.AGENT_NAME.match(entry))
    }
    original = {agent.name: agent for agent in plan}
    positions = {agent.name: i for i, agent in enumerate(plan)}
    # An unselected card between two selected ones still orders them.
    upstream: dict[str, set[str]] = {}
    for card, body in card_sections(guide).items():
        for label, field in re.findall(
            r"(?m)^- (Blocked by|Blocks|Dependencies): (.*)$", body
        ):
            for ref in map(tier.normalise_card, re.findall(r"\bIMPL-\d+\b", field)):
                later, earlier = (ref, card) if label == "Blocks" else (card, ref)
                upstream.setdefault(tier.normalise_card(later), set()).add(
                    tier.normalise_card(earlier)
                )
    ownership = {
        agent.name: plan_ownership(guide, agent.wave)[agent.name] for agent in selected
    }
    dependencies: dict[str, set[str]] = {}
    batches: list[list[tier.PlanAgent]] = []
    for agent in selected:
        if agent.assigned_tier is None:
            raise RoundEvidenceError(
                f"{agent.name} has no tier; {next_step(ROUTE_PLAN_ADMISSION)}"
            )
        needed: set[str] = set()
        queue = list(agent.cards)
        while queue:
            found = upstream.get(tier.normalise_card(queue.pop()), set()) - needed
            needed |= found
            queue.extend(found)
        dependencies[agent.name] = needed
        members = [agent]
        for batch in batches[:]:
            if any(
                dependencies[other.name].intersection(agent.cards)
                or dependencies[agent.name].intersection(other.cards)
                or shared_ownership(ownership[agent.name], ownership[other.name])
                for other in batch
            ):
                members.extend(batch)
                batches.remove(batch)
        members.sort(key=lambda member: positions[member.name])
        batches.append(members)

    bullets = []
    workstreams = set()
    for members in sorted(batches, key=lambda group: positions[group[0].name]):
        first = members[0]
        entry = entries[first.name]
        workstream = wave_driver.WORKSTREAM_NAME.search(entry.partition("** — ")[0])
        name = workstream[1] if workstream else first.name.split()[-1]
        if name.casefold() in workstreams:
            prefix, number = name, positions[first.name] + 1
            while f"{prefix}{number}".casefold() in workstreams:
                number += 1
            name = f"{prefix}{number}"
            if workstream:
                start, end = workstream.span(1)
                entry = entry[:start] + name + entry[end:]
            else:
                end = len(f"- **{first.name}")
                entry = f"{entry[:end]} — Workstream {name}{entry[end:]}"
        workstreams.add(name.casefold())
        if len(members) == 1 and first.cards == original[first.name].cards:
            bullets.append(entry)
            continue
        joined = ", ".join(card for member in members for card in member.cards)
        entry = re.sub(r"\*\* — .*? — ", f"** — {joined} — ", entry, count=1)
        if len(members) > 1:
            files = dict.fromkeys(
                path
                for member in members
                for path in wave_driver.BACKTICKED.findall(
                    wave_driver.AGENT_FILES_FIELD.findall(entries[member.name])[0]
                )
                if path != "none"
            )
            strongest = max(
                members,
                key=lambda agent: (
                    tier.TIER_WORDS.index(str(agent.assigned_tier)),
                    tier.PROFILE_WORDS.index(agent.start_profile),
                ),
            )
            file_cell = ", ".join(f"`{path}`" for path in files) or "none"
            field = f"— files: {file_cell}".replace("\\", "\\\\")
            entry = wave_driver.AGENT_FILES_FIELD.sub(field, entry, count=1)
            entry = re.sub(
                r" — starting profile: .*?(?= — reasoning:|$)", "", entry, flags=re.I
            )
            entry = tier.REASONING_FIELD.sub(
                f"starting profile: {strongest.start_profile} — reasoning: {strongest.assigned_tier}",
                entry,
            )
        bullets.append(entry)

    heading = f"### Guide execution wave {wave}"
    if any(wave_driver.cross_module_wave(guide, agent.wave) for agent in selected):
        heading += " (cross-module)"
    # Keep the plan header and table, which carry the execution budget and lanes.
    metadata = re.sub(
        r"(?m)^### Guide execution wave [^\n]*\n?|^- \*\*Agent\b[^\n]*(?:\n +\S[^\n]*)*\n?",
        "",
        section,
    )
    start = guide.rindex(section)
    projected = metadata.rstrip() + "\n\n" + "\n".join((heading, *bullets))
    return guide[:start] + projected + "\n\n" + guide[start + len(section) :]


def repair_guide_text(
    root: Path,
    guide: Path,
    supplement: str | None,
    verification: str | None,
    *,
    recheck_readers: bool = True,
    wave: int | None = None,
    cards: Sequence[str] | None = None,
) -> str:
    if supplement is not None and verification is None:
        raise RoundEvidenceError(
            f"measurement repair needs both supplement and verification; {next_step(ROUTE_PLAN_ADMISSION_REPAIR)}"
        )
    text = guide.read_text()
    if supplement is not None and verification is not None:
        guide_path = guide.resolve().relative_to(root.resolve()).as_posix()
        corrections = repair_measurement_corrections(
            root.resolve(),
            guide_path,
            verification,
            supplement,
            recheck_readers=recheck_readers,
        )
        text = effective_repair_guide(text, corrections)
    return (
        repair_wave_plan(text, wave, cards, verification) if wave is not None else text
    )


def repair_feasibility(
    root: Path,
    guide_path: str,
    verification: str,
    supplement: str | None,
    cards: Sequence[str] | None,
    *,
    attempt_cards: Sequence[str] | None = None,
    recheck_readers: bool = True,
) -> tuple[dict[str, str], ...]:
    from tools.report_preflight import _guard
    from tools.round_close import _committed_text
    from tools.reader_dependencies import feasibility_errors

    guard = _guard()
    corrections = (
        repair_measurement_corrections(
            root, guide_path, verification, supplement, recheck_readers=recheck_readers
        )
        if supplement is not None
        else ()
    )
    guide_physical = physical_path(root, guide_path)
    guide = guard.parse_artifact(root, root / guide_physical)
    # A guide with no verification (`none`) has no reader-dependency rows.
    report_text = (
        "" if verification == "none" else _committed_text(root, verification)[1]
    )
    # A target-IV replan's first attempt is fed by its predecessor guide's head;
    # that head's reader-dependency rows bind the predecessor's cards, never the
    # replanned guide's, so they are resolved against the guide that owns them.
    from tools.round_close import artifact_file, canonical_ref, source_field

    feedback_source = source_field(report_text)[:1]
    dependency_guide = (
        guard.parse_artifact(root, artifact_file(root, feedback_source[0]))
        if feedback_source
        and canonical_ref(feedback_source[0]) != canonical_ref(guide_path)
        else guide
    )

    def load_origin(path: str) -> tuple[Any, str]:
        physical, text = _committed_text(root, path)
        return guard._artifact_from_text(physical, text)[0], text

    def exact_selection(values: Sequence[str] | None) -> frozenset[str]:
        if not values:
            raise RoundEvidenceError(
                f"repair dispatch requires explicit nonempty --cards; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
            )
        known = {
            tier.normalise_card(card.key.rpartition("#")[2]): card.key
            for card in guide.cards
        }
        normalized = [tier.normalise_card(value.rpartition("#")[2]) for value in values]
        if (
            len(set(normalized)) != len(normalized)
            or not set(normalized) <= known.keys()
        ):
            raise RoundEvidenceError(
                f"repair cards contain duplicates or unknown guide cards; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
            )
        if any(
            "#" in value and canonical_ref(value.rpartition("#")[0]) != guide.ref_path
            for value, card in zip(values, normalized, strict=True)
        ):
            raise RoundEvidenceError(
                f"repair cards name a different guide; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
            )
        return frozenset(known[card] for card in normalized)

    launched = exact_selection(cards)
    selected = exact_selection(attempt_cards) if attempt_cards is not None else launched
    # The guide's own spelling of each card (`#IMPL-01` or `#IMPL-1`).
    known_cards = {
        tier.normalise_card(card.key.rpartition("#")[2]): card.key
        for card in guide.cards
    }
    if not launched <= selected:
        raise RoundEvidenceError(
            f"worker cards escape the admitted attempt; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
        )
    for correction in corrections:
        if correction.get("historical_closure"):
            owner = next(
                (
                    agent
                    for agent in tier.read_plan(read_artifact(root, guide_physical))
                    if agent.name == correction["execution_owner"]
                ),
                None,
            )
            if owner is None or not any(
                known_cards.get(tier.normalise_card(card)) in selected
                for card in owner.cards
            ):
                raise RoundEvidenceError(
                    f"historical reader owner is absent from the admitted attempt; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
                )
    errors = (
        feasibility_errors(
            report_text,
            verification,
            dependency_guide,
            corrections,
            selected,
            loader=load_origin,
            root=root,
        )
        if recheck_readers
        else []
    )
    if errors:
        raise RoundEvidenceError(
            "repair infeasible before dispatch: "
            + "; ".join(errors)
            + "; "
            + next_step(ROUTE_MEASUREMENT_REPAIR)
        )
    return corrections


#: A decision-register entry identity, as `references/continuous-mode.md` numbers them.
DECISION_ENTRY = re.compile(r"D-\d+")


def _code_spans(cell: Any) -> list[str]:
    """The nonempty code spans of one parsed table cell."""
    return [
        child.content
        for child in (cell.children or [] if cell is not None else [])
        if child.type == "code_inline" and child.content.strip()
    ]


def _register_entries(text: str, entry: str) -> list[dict[str, Any]]:
    """Every table row of *text* whose `#` cell is *entry*, keyed by its header."""
    headers: list[str] = []
    cells: list[Any] = []
    header = False
    rows: list[dict[str, Any]] = []
    for token in MarkdownIt("commonmark").enable("table").parse(text):
        if token.type in {"thead_open", "thead_close"}:
            header = token.type == "thead_open"
        elif token.type == "tr_open":
            cells = []
        elif token.type == "inline":
            cells.append(token)
        elif token.type == "tr_close":
            if header:
                headers = [cell.content.strip() for cell in cells]
            elif len(cells) == len(headers):
                row = dict(zip(headers, cells, strict=True))
                if "#" in row and row["#"].content.strip() == entry:
                    rows.append(row)
    return rows


def parked_decision_entries(
    root: Path, guide: str, references: Sequence[str], *, revision: str = "HEAD"
) -> tuple[list[dict[str, str]], list[str]]:
    """Resolve exact decision entries cited for dirty cards parked by a repair."""
    from tools.delegated_routing import _DECISION_LOCATION
    from tools.round_close import canonical_ref

    parked: list[dict[str, str]] = []
    reasons: list[str] = []
    for reference in references:
        path, _, entry = reference.partition("#")
        rows: list[dict[str, Any]] = []
        if DECISION_ENTRY.fullmatch(entry) and _DECISION_LOCATION.fullmatch(path):
            try:
                physical = committed_physical_path(root, revision, path)
                rows = _register_entries(
                    blob_at(root, revision, physical).decode(), entry
                )
            except (GitReadFailed, LifecyclePathError, RoundEvidenceError):
                rows = []
        if len(rows) != 1:
            reasons.append(
                f"{reference} parks nothing: no single entry {entry} is committed "
                f"in a decision register at {revision}"
            )
            continue
        named = {
            code.rpartition("#")[2]
            for code in _code_spans(rows[0].get("Gate / card ref"))
            if canonical_ref(code.rpartition("#")[0]) == canonical_ref(guide)
            and re.fullmatch(r"IMPL-\d+", code.rpartition("#")[2])
        }
        question = rows[0].get("The exact question")
        retest = _code_spans(rows[0].get("Re-test command"))
        if len(named) != 1:
            reasons.append(
                f"{reference} parks nothing: no single card of {guide} in `Gate / card ref`"
            )
        elif question is None or not question.content.strip():
            reasons.append(f"{reference} parks nothing: no `The exact question` text")
        elif not retest:
            reasons.append(f"{reference} parks nothing: no `Re-test command` code span")
        else:
            parked.append(
                {
                    "card": named.pop(),
                    "decision": reference,
                    "question": question.content.strip(),
                    "retest_command": retest[0],
                }
            )
    return parked, reasons


#: A decision-register row's own `#` cell, `D-nn`, opening its table line.


def _comparable(context: Mapping[str, Any]) -> str:
    return canonical_json(attempt_identity.context_binding(context))


def _admit_measurement_corrections(
    state: Any, cards: frozenset[str], corrections: Sequence[dict[str, str]]
) -> None:
    from tools import cycle_fold, round_close

    cycle = state.cycle
    sources = {
        cycle.finding(ref) for refs in state.guide.record.cards.values() for ref in refs
    }
    contract = round_close._phase_contract()
    rows = contract._normalise_measurement_corrections(
        tuple(contract.RepairMeasurementCorrection(**row) for row in corrections)
    )
    for row in rows:
        iv = cycle.finding(row.finding_identity or row.adjudication)
        if not state.begun or state.head is None:
            reason = "measurement correction requires dirty repair"
        elif (
            canonical_ref(row.verification_head or row.adjudication.rpartition("#")[0])
            != state.head.ref
        ):
            reason = "measurement correction requires the exact independent verification head"
        elif row.historical_closure:
            goal = cycle.facts.text(state.package["Goal doc"]) or ""
            if (
                row.goal_doc == state.package["Goal doc"]
                and row.goal_sha256 == hashlib.sha256(goal.encode()).hexdigest()
                and row.source.rpartition("#")[0] in cycle.roots
                and row.card not in state.guide.record.cards
                and cycle.finding(row.source) not in sources
            ):
                continue
            reason = "historical reader must preserve original Goal acceptance outside recovery cards"
        elif row.dependency_card and (
            row.dependency_card not in cards & state.cards.dirty
            or cycle.finding(row.dependency_source) not in sources
            or row.card not in state.cards.verified & state.guide.record.cards.keys()
        ):
            reason = "reader dependency requires a verified owner and a selected dirty target source/card"
        elif not row.dependency_card and row.card not in cards & state.cards.dirty:
            reason = "measurement correction must belong to a selected dirty card"
        elif iv not in cycle.opened or not any(
            iv in cycle_fold.naming_ivs(cycle, check, row.card)
            for check in cycle.chain.checks
        ):
            reason = (
                "measurement correction requires the admitted IV for its exact card"
            )
        elif cycle.finding(row.source) not in sources:
            reason = "measurement correction must retain the target source requirement"
        else:
            continue
        raise RoundEvidenceError(f"{reason}; {next_step(ROUTE_MEASUREMENT_REPAIR)}")


def repair_preflight(
    root: Path,
    guide: str,
    verification: str,
    ledger: Path,
    supplement: str | None,
    cards: Sequence[str] | None,
    *,
    recheck_readers: bool = True,
    outcomes: Sequence[str] = (),
    parked: Sequence[str] = (),
    global_gate_resumption: str | None = None,
    budget_amendments: Sequence[str] = (),
    evidence_only: bool = False,
    pending_attempt: attempt_identity.AttemptIdentity | None = None,
    wave: bool = False,
    closing: bool = False,
) -> dict[str, Any]:
    """Read the exact attempt and its next delivery round before dispatch."""
    from tools import cycle_fold, round_close

    root = root.resolve()
    guide, guide_text = round_close._committed_text(root, guide)
    ledger_path = ledger.resolve().relative_to(root).as_posix()
    round_close._committed_text(root, ledger_path)
    if verification != "none":
        verification, _ = round_close._committed_text(root, verification)
    package = round_close._resume_package_tuple(guide_text)
    inputs = {
        "guide": guide,
        "verification": verification,
        "ledger": ledger_path,
        "supplement": supplement,
        **({"outcomes": list(outcomes)} if outcomes else {}),
        **({"parked": list(parked)} if parked else {}),
        **(
            {"global_gate_resumption": global_gate_resumption}
            if global_gate_resumption is not None
            else {}
        ),
        **({"budget_amendments": list(budget_amendments)} if budget_amendments else {}),
        **({"evidence_only": True} if evidence_only else {}),
    }
    state = round_close.cycle_state(
        root,
        guide,
        ledger=ledger,
        amendments=budget_amendments,
        act=global_gate_resumption,
    )
    selected = None if cards is None else _attempt_refs(root, guide, cards)
    _, goal_text = round_close._committed_text(root, package["Goal doc"])
    for path in (
        package["Parent cycle"],
        *budget_amendments,
        *outcomes,
    ):
        if path != "none — standalone goal":
            round_close._committed_text(root, path)
    if outcomes:
        round_close._require_committed_lifecycle_corpus(
            root, boundary="repair-preflight"
        )
    for path in round_close.source_field(goal_text, "Source reports"):
        round_close._committed_text(root, path)
    for path in state.budget_amendments:
        round_close._committed_text(root, path)
    for path in (
        *state.chain.placed,
        *(item.decision.partition("#")[0] for item in state.cycle.acts.values()),
    ):
        round_close._committed_text(root, path)
    if state.closing or state.cycle.decided:
        round_close._require_committed_lifecycle_corpus(
            root, boundary="repair-preflight"
        )
    if closing and verification == "none" and state.chain.segments[-1].effect:
        # Effect waves already replayed the closing outcome at their start.
        verification = state.feedback
    continuing = None
    if state.running and (pending_attempt is not None or closing):
        item = state.chain.segments[-1].rounds[-1]
        record = item.reports[-1].record
        existing = attempt_identity.report_identity(
            (
                item.guide,
                item.feedback if state.head else canonical_ref(state.feedback),
            ),
            record.supplement,
            record.results,
        )
        if closing:
            # Final close may extend the report with later waves of this attempt.
            pending_attempt = attempt_identity.report_identity(
                (canonical_ref(guide), canonical_ref(verification)),
                canonical_ref(supplement) if supplement is not None else None,
                record.results
                if selected is not None and record.results.keys() <= selected
                else (),
            )
        if pending_attempt == existing:
            continuing = frozenset(existing.cards)
    summary = state.summary()
    entries, unparked = parked_decision_entries(root, guide, parked)
    parked_refs = []
    for row in entries:
        (ref,) = _attempt_refs(root, guide, [row["card"]])
        if ref not in state.guide.record.cards:
            unparked.append(
                f"{row['decision']} parks nothing: {guide} has no {row['card']}"
            )
        else:
            parked_refs.append(ref)
    parked_cards = frozenset(parked_refs)
    if len(parked_cards) != len(parked_refs):
        raise RoundEvidenceError(
            f"duplicate parked card entries; {next_step(ROUTE_REPAIR_PREFLIGHT_PARKED)}"
        )
    admitted = cycle_fold.attempt_admission(
        state,
        guide,
        verification,
        selected,
        wave=wave,
        parked=parked_cards,
        continuing=continuing,
        admitted=frozenset(pending_attempt.cards)
        if pending_attempt is not None
        else None,
    )
    first_replan = not state.begun and state.guide.ref != package["First guide"]
    if unparked and first_replan and admitted.reason is None:
        return {
            "launch_admitted": False,
            "reason": "; ".join(unparked),
            "state": summary,
        }
    if admitted.reason is not None:
        if admitted.reason.startswith("implementation attempt must equal"):
            if not parked:
                raise round_close._phase_contract().ScopeViolation(admitted.reason)
            details = [admitted.reason, *unparked]
            if selected is not None and admitted.cards - selected:
                details.insert(
                    1,
                    "omitted and not parked: "
                    + ", ".join(sorted(admitted.cards - selected)),
                )
            raise RoundEvidenceError(
                "; ".join(details) + "; " + next_step(ROUTE_REPAIR_PREFLIGHT_PARKED)
            )
        return {"launch_admitted": False, "reason": admitted.reason, "state": summary}
    corrections: tuple[dict[str, str], ...]
    if cards is None:
        selected, corrections = admitted.cards, ()
    else:
        if (
            selected is None
            or len(selected) != len(cards)
            or any(
                "#" in card
                and canonical_ref(card.rpartition("#")[0]) != canonical_ref(guide)
                for card in cards
            )
        ):
            raise RoundEvidenceError(
                f"repair cards contain duplicates or unknown guide cards; {next_step(ROUTE_REPAIR_PREFLIGHT)}"
            )
        corrections = repair_feasibility(
            root,
            guide,
            verification,
            supplement,
            cards,
            recheck_readers=recheck_readers,
        )
        _admit_measurement_corrections(state, selected, corrections)
    readers = immutable_readers(corrections)
    if first_replan:
        summary["next_attempt"] = admitted.round
    return {
        "launch_admitted": True,
        "reason": None,
        "state": summary,
        **({} if first_replan else {"delivery_round": admitted.round}),
        "attempted_cards": sorted(selected),
        "measurement_corrections": corrections,
        **({"immutable_readers": readers} if readers else {}),
        **({"parked_cards": sorted(parked_cards)} if parked else {}),
        "inputs": inputs,
    }


#: The context-free dispatch refusal: the oracle's own reason follows it.
ORACLE_DISPATCH_REFUSAL = "the cycle state refuses this dispatch: "
#: The final close's refusal of a context-free attempt: the oracle's reason follows.
ORACLE_ATTEMPT_REFUSAL = "the cycle state refuses this attempt: "


def _attempt_refs(root: Path, guide: str, cards: Sequence[str]) -> frozenset[str]:
    """Each card as the cycle state keys it: the guide's own spelling."""
    from tools import round_close
    from tools.report_preflight import _guard

    spelled = {
        tier.normalise_card(card.key.rpartition("#")[2]): card.key.rpartition("#")[2]
        for card in _guard().parse_artifact(root, root / guide).cards
    }
    return frozenset(
        f"{round_close.canonical_ref(guide)}#"
        + spelled.get(
            tier.normalise_card(card.rpartition("#")[2]), card.rpartition("#")[2]
        )
        for card in cards
    )


def _oracle_dispatch_reading(
    root: Path,
    guide: str,
    verification: str,
    ledger: Path,
    cards: Sequence[str],
    budget_amendments: Sequence[str] = (),
    *,
    supplement: str | None = None,
    recheck_readers: bool = False,
    global_gate_resumption: str | None = None,
    parked: Sequence[str] = (),
) -> tuple[dict[str, str], ...]:
    """Read the whole attempt's admission for this wave's subset."""
    try:
        admission = repair_preflight(
            root,
            guide,
            verification,
            ledger,
            supplement,
            cards,
            budget_amendments=budget_amendments,
            recheck_readers=recheck_readers,
            global_gate_resumption=global_gate_resumption,
            parked=parked,
            wave=True,
        )
        reason = admission["reason"]
    except ValueError as error:
        reason = str(error) or type(error).__name__
    if reason:
        raise RoundEvidenceError(
            ORACLE_DISPATCH_REFUSAL + reason + "; " + next_step(ROUTE_REPAIR_PREFLIGHT)
        )
    return tuple(admission.get("measurement_corrections", ()))


def oracle_attempt_errors(
    root: Path,
    guide: str,
    verification: str,
    supplement: str | None,
    cards: Sequence[str],
    budget_amendments: Sequence[str] = (),
    *,
    global_gate_resumption: str | None = None,
    context: Path | None = None,
) -> list[str]:
    """Read the dispatch binding for the whole attempt at final close."""
    guide_path = physical_path(root, guide)
    ledger = _oracle_ledger(root, read_artifact(root, guide_path, encoding="utf-8"))
    if ledger is None:
        return []
    try:
        if context is not None:
            repair_dispatch_context(
                root,
                guide,
                verification,
                supplement,
                cards,
                context,
                recheck_readers=False,
                closing=True,
            )
            return []
        admitted = repair_preflight(
            root,
            guide,
            verification,
            ledger,
            supplement,
            list(cards),
            budget_amendments=budget_amendments,
            global_gate_resumption=global_gate_resumption,
            closing=True,
        )
    except ValueError as error:
        return [ORACLE_ATTEMPT_REFUSAL + str(error)]
    if not admitted["launch_admitted"]:
        return [ORACLE_ATTEMPT_REFUSAL + str(admitted["reason"])]
    return []


def _oracle_ledger(root: Path, guide_text: str) -> Path | None:
    """The one live ledger of a Goal-package cycle guide, which the oracle replays.

    A standalone guide or Goal keeps no cycle ledger, so no oracle reads it.
    """
    from tools import inner_redispatch

    parent = inner_redispatch._parent_cycle(guide_text)
    if parent is None or inner_redispatch._field(guide_text, "Goal doc") is None:
        return None
    ledgers = inner_redispatch.cycle_ledgers(root, parent)
    return root / ledgers[0] if len(ledgers) == 1 else None


def writer_cards(guide: str) -> set[str]:
    """Cards with a writer that owns files in the original plan."""
    ownership = _all_plan_ownership(guide)
    return {
        tier.normalise_card(card)
        for agent in tier.read_plan(guide)
        if ownership.get(f"{agent.wave}:{agent.name}")
        for card in agent.cards
    }


WRITERLESS_FILES = (" — files: none — ", " — files: `none` — ")


def prepare_attempt_cards(
    root: Path,
    guide: str,
    text: str,
    wave: int,
    cards: Sequence[str] | None,
    verification: str | None,
    request: object,
) -> Sequence[str] | None:
    """Scope a planned writer batch and read the first attempt's admission."""
    from tools import inner_redispatch, round_close

    ledger = _oracle_ledger(root, text)
    if ledger is None:
        return cards
    writerless_plan = any(field in text for field in WRITERLESS_FILES)
    state = (
        round_close.cycle_state(
            root,
            guide,
            ledger=ledger,
            amendments=inner_redispatch.budget_amendments(request),
        )
        if writerless_plan
        or (cards is None and (verification or "**Decision needed:**" in text))
        else None
    )
    if cards is None and verification is not None and state is not None and state.begun:
        # The repair feasibility check requires an explicit worker selection.
        return None
    wave_cards = (
        [
            card
            for agent in tier.read_plan(text)
            if agent.wave == wave
            for card in agent.cards
        ]
        if cards is None
        else list(cards)
    )
    selected = wave_cards
    if state is not None:
        excluded = state.guide.record.cards.keys() - state.attempt_selection
        if cards is not None:
            excluded -= state.writer_cards | state.awaiting_decision.keys()
        skip = {tier.normalise_card(ref.rpartition("#")[2]) for ref in excluded}
        selected = [
            card
            for card in wave_cards
            if tier.normalise_card(card.rpartition("#")[2]) not in skip
        ]
    feedback = request.get("feedback") if isinstance(request, Mapping) else None
    act = inner_redispatch.resumed_act(root, guide, feedback)
    if verification is None and (feedback in (None, "initial") or act):
        _oracle_dispatch_reading(
            root,
            guide,
            str(act["feedback"]) if act else "none",
            ledger,
            selected,
            inner_redispatch.budget_amendments(request),
            global_gate_resumption=str(feedback) if act else None,
        )
    return cards if selected == wave_cards and verification is None else selected


def effect_first_pass_admission(
    root: Path,
    guide: str,
    guide_text: str,
    request: object,
    cards: Sequence[str] | None,
    attempt_context: Path | None,
    verification: str | None,
) -> bool:
    """Require the cycle state to admit an EFF replan's first dispatch."""
    from tools import inner_redispatch, round_close

    feedback = request.get("feedback") if isinstance(request, Mapping) else None
    if (
        not isinstance(feedback, str)
        or feedback == "initial"
        or not inner_redispatch.eff_replan_feedback(root, guide, guide_text, feedback)
        or _oracle_ledger(root, guide_text) is None
    ):
        return False
    _, outcome_text = round_close._committed_text(root, feedback)
    closing = round_close.canonical_ref(
        round_close._unquoted(
            round_close._package_field(outcome_text, "Closing report")
        )
        or ""
    )
    if verification is not None and round_close.canonical_ref(verification) != closing:
        raise RoundEvidenceError(
            f"an EFF replan's first pass takes its outcome's Closing report as --verification; {next_step(ROUTE_REPAIR_PREFLIGHT_EFFECT)}"
        )
    if attempt_context is None:
        raise RoundEvidenceError(
            "an EFF replan's first pass needs the cycle state's admission: run "
            "round_evidence.py repair-preflight with its closing report as --verification, "
            "every card, the ordered --outcome reports, and "
            f"pass its JSON as --attempt-context; {next_step(ROUTE_REPAIR_PREFLIGHT_EFFECT)}"
        )
    try:
        recorded = json.loads(attempt_context.read_text(encoding="utf-8"))
        context_verification = recorded["inputs"]["verification"]
        selected = recorded["attempted_cards"] if cards is None else list(cards)
    except (OSError, KeyError, TypeError, ValueError) as error:
        detail, route = untail(error, ROUTE_REPAIR_PREFLIGHT_EFFECT)
        raise RoundEvidenceError(
            f"invalid attempt context: {detail}; {next_step(route)}"
        ) from error
    if (
        not isinstance(context_verification, str)
        or round_close.canonical_ref(context_verification) != closing
    ):
        raise RoundEvidenceError(
            "invalid attempt context: an EFF replan's first pass is admitted from its "
            f"outcome's Closing report; {next_step(ROUTE_REPAIR_PREFLIGHT_EFFECT)}"
        )
    repair_dispatch_context(
        root,
        guide,
        context_verification,
        None,
        selected,
        attempt_context,
    )
    return True


def attempt_context_digest(context: object) -> str | None:
    """Identify a saved preflight by its binding, as dispatch and report-kit do."""
    return attempt_identity.attempt_context_digest(context)


def repair_dispatch_context(
    root: Path,
    guide: str,
    verification: str,
    supplement: str | None,
    cards: Sequence[str] | None,
    context: Path | None,
    *,
    recheck_readers: bool = True,
    budget_amendments: Sequence[str] = (),
    closing: bool = False,
) -> tuple[dict[str, str], ...]:
    """Recompute the existing preflight result; it is context, never scope authority."""
    attempt_cards = None
    if context is not None:
        try:
            value = json.loads(context.read_text())
            inputs = value["inputs"]
            outcomes = inputs.get("outcomes", [])
            if not isinstance(outcomes, list) or any(
                not isinstance(path, str) for path in outcomes
            ):
                raise ValueError("attempt context has invalid outcome evidence")
            # Older saved attempts may carry the retired hint.
            outcome_inputs = inputs.keys() & {"outcomes", "outcome_accounting"}
            parked = inputs.get("parked", [])
            if not isinstance(parked, list) or any(
                not isinstance(reference, str) for reference in parked
            ):
                raise ValueError("attempt context has invalid parked entries")
            resumption_inputs = {
                key: inputs[key] for key in ("global_gate_resumption",) if key in inputs
            }
            if any(
                not isinstance(reference, str) or not reference
                for reference in resumption_inputs.values()
            ):
                raise ValueError("attempt context has invalid resumption references")
            global_gate_resumption = resumption_inputs.get("global_gate_resumption")
            recorded_amendments = inputs.get("budget_amendments", [])
            if not isinstance(recorded_amendments, list) or any(
                not isinstance(path, str) or not path for path in recorded_amendments
            ):
                raise ValueError("attempt context has invalid budget amendments")
            evidence_inputs = {k: inputs[k] for k in ("evidence_only",) if k in inputs}
            if any(value is not True for value in evidence_inputs.values()):
                raise ValueError("attempt context has an invalid evidence-only entry")
            recorded_ledger = inputs["ledger"]
            # The context names this dispatch's attempt, compared by the owner;
            # its remaining inputs are exactly the ones read above.
            if (
                not attempt_identity.same_dispatch(
                    {
                        "guide": inputs.get("guide"),
                        "verification": inputs.get("verification"),
                        "measurement_repairs": inputs.get("supplement"),
                    },
                    {
                        "guide": guide,
                        "verification": verification,
                        "measurement_repairs": supplement,
                    },
                )
                or set(inputs)
                != {
                    "guide",
                    "verification",
                    "ledger",
                    "supplement",
                    *outcome_inputs,
                    *(("parked",) if "parked" in inputs else ()),
                    *resumption_inputs,
                    *(("budget_amendments",) if "budget_amendments" in inputs else ()),
                    *evidence_inputs,
                }
                or not value["launch_admitted"]
            ):
                raise ValueError("attempt context differs from dispatch")
            ledger = Path(recorded_ledger)
            if ledger.is_absolute() or ".." in ledger.parts:
                raise ValueError("attempt ledger escapes repository")
            attempt_cards = value["attempted_cards"]
            if not isinstance(attempt_cards, list) or not all(
                isinstance(card, str) for card in attempt_cards
            ):
                raise ValueError("attempt context has no exact card set")
            pending_attempt = attempt_identity.report_identity(
                (canonical_ref(inputs["guide"]), canonical_ref(inputs["verification"])),
                canonical_ref(inputs["supplement"]) if inputs["supplement"] else None,
                (canonical_ref(card) for card in attempt_cards),
            )
            fresh = repair_preflight(
                root,
                guide,
                verification,
                root / ledger,
                supplement,
                cards if closing else attempt_cards,
                recheck_readers=recheck_readers,
                outcomes=outcomes,
                parked=parked,
                global_gate_resumption=global_gate_resumption,
                budget_amendments=recorded_amendments,
                evidence_only=bool(evidence_inputs),
                pending_attempt=pending_attempt,
                closing=closing,
            )
            if not fresh["launch_admitted"]:
                raise ValueError(f"attempt is no longer admitted: {fresh['reason']}")
            if closing:
                fresh["attempted_cards"] = attempt_cards
            if _comparable(fresh) != _comparable(value):
                raise ValueError(
                    "attempt context is stale or altered; repeat repair-preflight"
                )
            if closing:
                return tuple(fresh["measurement_corrections"])
            if cards and (
                added := _attempt_refs(root, guide, cards) - set(attempt_cards)
            ):
                # The wave may add a question answered after this preflight.
                _oracle_dispatch_reading(
                    root,
                    guide,
                    verification,
                    root / ledger,
                    cards,
                    recorded_amendments,
                    supplement=supplement,
                    global_gate_resumption=global_gate_resumption,
                    parked=parked,
                )
                attempt_cards.extend(sorted(added))
        except (OSError, KeyError, TypeError, ValueError) as error:
            detail, route = untail(error, ROUTE_REPAIR_PREFLIGHT)
            raise RoundEvidenceError(
                f"invalid attempt context: {detail}; {next_step(route)}"
            ) from error
    elif recheck_readers and cards:
        # No context: the dispatch may be one wave of its attempt, so the oracle
        # bounds its cards here and judges the whole attempt at its final close
        # (`oracle_attempt_errors`; `pragmatic-review-report-v154.md#CR-01`).
        guide_path = physical_path(root, guide)
        cycle_ledger = _oracle_ledger(
            root, read_artifact(root, guide_path, encoding="utf-8")
        )
        if cycle_ledger is not None:
            return _oracle_dispatch_reading(
                root,
                guide,
                verification,
                cycle_ledger,
                cards,
                budget_amendments,
                supplement=supplement,
                recheck_readers=True,
            )
    return repair_feasibility(
        root,
        guide,
        verification,
        supplement,
        cards,
        attempt_cards=attempt_cards,
        recheck_readers=recheck_readers,
    )


def append_failure_row(
    register: Path, diagnosis: Mapping[str, Any], observed_against: str
) -> str:
    """Append a complete failure record. Incomplete evidence leaves the register untouched."""
    cells = [str(diagnosis.get(field, "")).strip() for field in FAILURE_CELLS]
    cells.append(observed_against.strip())
    empty = [
        name
        for name, cell in zip((*FAILURE_CELLS, "observed against"), cells, strict=True)
        if not cell
    ]
    if empty:
        raise RoundEvidenceError(
            f"failure entry names no {', '.join(empty)}; {next_step()}"
        )
    if any("|" in cell for cell in cells):
        raise RoundEvidenceError(
            f"failure entry cell carries a table delimiter; {next_step()}"
        )
    text = register.read_text(encoding="utf-8")
    if "| # | Guard |" not in text:
        raise RoundEvidenceError(
            f"{register} carries no failure-register table; {next_step()}"
        )
    numbers = [int(number) for number in FAILURE_ROW.findall(text)]
    identifier = f"F-{max(numbers, default=0) + 1:02d}"
    row = f"| {identifier} | " + " | ".join(cells) + " |\n"
    with register.open("a", encoding="utf-8") as stream:
        stream.write(row if text.endswith("\n") else "\n" + row)
    return identifier


# The canonical runtime identifier the Claude adapter reads from a transcript, e.g.
# `claude-opus-5-5`. A harness alias (`opus`, `sonnet`) never matches it: there is no
# alias table, so `launch_pair` refuses rather than guess a translation.
#: `claude-<family>-<version>`, optionally a dated snapshot (`-20251001`), which is
#: how the transcript names Haiku 4.5.
CANONICAL_CLAUDE_MODEL_ID = re.compile(r"^claude-[a-z]+-\d+(-\d+)?(-\d{8})?$")


# The capability floor `references/runtime-execution.md` states as registered
# runtime properties: implementation and probes may be delegated; protected
# work requires the execution and orchestrator runtime families to match.
DELEGABLE_CAPABILITIES = ("implementation", "probe")
ORCHESTRATOR_ONLY_CAPABILITIES = ("guide-authoring", "verification", "review")
CAPABILITIES = DELEGABLE_CAPABILITIES + ORCHESTRATOR_ONLY_CAPABILITIES


@dataclass(frozen=True)
class RuntimeEntry:
    """One registered runtime and its declared launch properties."""

    name: str
    runtime_family: str
    label: str
    adapter: NativeAdapter
    advisory_section: str
    catalogue_probe: str | None
    sandboxes: tuple[str, ...]
    capabilities: frozenset[str]
    pair_source: str
    binary_name: str | None = None
    thread_client: str | None = None
    pair_resolver: Callable[..., tuple[str, str]] | None = None


def _claude_entry(name: str) -> RuntimeEntry:
    """One Claude alias, whose pair comes from the native call's arguments."""

    return RuntimeEntry(
        name=name,
        runtime_family="claude",
        label="Claude",
        adapter=ADAPTERS[name],
        advisory_section="## Advisory calibration",
        catalogue_probe=None,
        sandboxes=(),
        capabilities=frozenset(CAPABILITIES),
        pair_source="arguments",
    )


RUNTIME_REGISTRY: Mapping[str, RuntimeEntry] = {
    "claude": _claude_entry("claude"),
    "claude-code": _claude_entry("claude-code"),
    "codex": RuntimeEntry(
        name="codex",
        runtime_family="codex",
        label="Codex",
        adapter=ADAPTERS["codex"],
        advisory_section="### Delegated Codex CLI calibration",
        catalogue_probe="model/list",
        sandboxes=("read-only", "workspace-write"),
        capabilities=frozenset(DELEGABLE_CAPABILITIES),
        pair_source="argv",
        binary_name="codex",
        thread_client="codex_thread.py",
        pair_resolver=resolve_codex_pair,
    ),
    # An agy swarm member's pair is the model ID its launch plan pins, proven by
    # its collection record; its capabilities are the two roles the measured
    # swarm run proved: a `share` writer and an `inherit` reviewer.
    "antigravity": RuntimeEntry(
        name="antigravity",
        runtime_family="antigravity",
        label="Antigravity",
        adapter=ADAPTERS["antigravity"],
        advisory_section="Under `agy`, read: `references/antigravity-runtime.md`",
        catalogue_probe="agy models",
        sandboxes=(),
        capabilities=frozenset({"implementation", "review"}),
        pair_source="swarm",
    ),
}


def registered_runtime(name: object) -> RuntimeEntry:
    """Look one runtime up by name; an unregistered name is refused by name.

    Every route in this module reads its branch off the returned entry. There is
    no default entry and no nearest match: a name the registry does not carry
    ends the read here, naming itself and what is registered.
    """

    known = ", ".join(sorted(RUNTIME_REGISTRY))
    if not isinstance(name, str) or not name:
        raise RoundEvidenceError(
            f"UNREGISTERED_RUNTIME: launch call names no runtime; registered: {known}; {next_step(ROUTE_DECLARE)}"
        )
    entry = RUNTIME_REGISTRY.get(name)
    if entry is None:
        raise RoundEvidenceError(
            f"UNREGISTERED_RUNTIME: {name!r} is not a registered runtime; "
            f"registered: {known}; {next_step(ROUTE_DECLARE)}"
        )
    return entry


def resolve_delegated_pair(
    runtime: str,
    tier: str,
    profile: str,
    catalogue: Mapping[str, Any],
    *,
    contract: str | None = None,
) -> tuple[str, str]:
    """Use the registered resolver with the runtime's contract section and live catalogue."""

    entry = registered_runtime(runtime)
    if entry.pair_resolver is None:
        raise RoundEvidenceError(
            f"UNRESOLVED_DELEGATED_PAIR: {entry.name!r} resolves its pair from the "
            f"launch call's own selectors, not from a catalogue; {next_step()}"
        )
    return entry.pair_resolver(tier, profile, catalogue, contract=contract)


def admit_capability(
    runtime: object, capability: str, *, orchestrator_runtime: object | None = None
) -> RuntimeEntry:
    """Require the orchestrator's runtime family for protected capabilities when explicitly supplied."""

    if capability not in CAPABILITIES:
        raise RoundEvidenceError(
            f"UNKNOWN_CAPABILITY: {capability!r} is not a declared capability; "
            f"declared: {', '.join(CAPABILITIES)}; {next_step()}"
        )
    entry = registered_runtime(runtime)
    orchestrator = (
        registered_runtime(orchestrator_runtime)
        if orchestrator_runtime is not None
        else None
    )
    if capability in ORCHESTRATOR_ONLY_CAPABILITIES and orchestrator is not None:
        if entry.runtime_family != orchestrator.runtime_family:
            raise RoundEvidenceError(
                f"CAPABILITY_NOT_DELEGABLE: {capability!r} never leaves the "
                "orchestrator's own runtime; execution runtime "
                f"{entry.name!r} does not match declared orchestrator runtime "
                f"{orchestrator.name!r}; {next_step(ROUTE_DECLARE)}"
            )
        return entry
    if capability not in entry.capabilities:
        raise RoundEvidenceError(
            f"CAPABILITY_NOT_DELEGABLE: {capability!r} never leaves the "
            f"orchestrator's own runtime; {entry.name!r} carries "
            f"{', '.join(sorted(entry.capabilities))}; {next_step(ROUTE_DECLARE)}"
        )
    return entry


def launch_pair(call: Mapping[str, Any]) -> tuple[str, str]:
    """Read explicit selectors from the actual call, with no config-file fallback."""

    model, effort = writer_launch_pair(call)
    if effort is None:
        raise RoundEvidenceError(
            f"ROUTING_EXPLICIT_PAIR_REQUIRED: launch call has no explicit model/effort pair; {next_step(ROUTE_DECLARE)}"
        )
    return model, effort


def writer_launch_pair(call: Mapping[str, Any]) -> tuple[str, str | None]:
    """A card writer's selectors: `launch_pair`, admitting a model with no effort.

    The effort half is ``None`` only for a Claude model the advisory column marks
    as taking no effort; every other missing effort is refused.
    """
    entry = registered_runtime(call.get("runtime"))
    if entry.pair_source == "swarm":
        swarm = call.get("swarm")
        model = swarm.get("model") if isinstance(swarm, Mapping) else None
        effort = swarm.get("effort") if isinstance(swarm, Mapping) else None
        if (
            not isinstance(model, str)
            or not isinstance(effort, str)
            or not model.endswith(f"-{effort}")
        ):
            raise RoundEvidenceError(
                f"SWARM_PAIR_SOURCE: {entry.label} launches through the agy swarm "
                "launch plan; its pair is the plan member's model, proven by the "
                f"member's collection record, never a launch call's arguments or argv; {next_step(ROUTE_DECLARE)}"
            )
        return model, effort
    if entry.runtime_family == "codex" and call.get("transport") == "native":
        from tools import codex_native

        codex_native.validate_call(call)
        pair = (call["arguments"]["model"], call["arguments"]["reasoning_effort"])
    elif entry.pair_source == "arguments":
        params = call.get("arguments", {})
        pair = (params.get("model"), params.get("effort"))
        model = pair[0]
        if (
            isinstance(model, str)
            and model
            and not CANONICAL_CLAUDE_MODEL_ID.match(model)
        ):
            raise RoundEvidenceError(
                "DECLARED_MODEL_IS_AN_ALIAS: "
                f"{model!r} is a harness alias, not the canonical runtime "
                "identifier the Claude adapter reads from the transcript "
                "(claude-<family>-<version>, e.g. claude-opus-5-5, claude-sonnet-5, "
                "claude-fable-5-1); declare the exact transcript id — no alias "
                f"table, no translation; {next_step(ROUTE_DECLARE)}"
            )
    else:
        argv = call.get("argv", [])
        if not isinstance(argv, list) or not all(isinstance(a, str) for a in argv):
            raise RoundEvidenceError(
                f"{entry.label} call must carry its exact exec argv; {next_step(ROUTE_DECLARE)}"
            )
        observed_exec = False
        launcher = call.get("launcher")
        if (
            len(argv) > 1
            and argv[1] == "exec"
            and isinstance(launcher, Mapping)
            and launcher.get("route") == "exec"
            and launcher.get("binary") == argv[0]
            and launcher.get("argv") == argv
            and Path(argv[0]).name != entry.binary_name
        ):
            from tools.launch_preconditions import require_installed_cli_observation

            require_installed_cli_observation(launcher)
            observed_exec = True
        is_exec = (
            len(argv) > 1
            and entry.binary_name is not None
            and (Path(argv[0]).name == entry.binary_name or observed_exec)
            and argv[1] == "exec"
        )
        is_thread = (
            len(argv) > 1
            and entry.thread_client is not None
            and Path(argv[1]).name == entry.thread_client
        )
        if not (is_exec or is_thread):
            raise RoundEvidenceError(
                f"{entry.label} call must carry its exact exec argv or thread client argv; {next_step(ROUTE_DECLARE)}"
            )
        models = [
            argv[i + 1] for i, arg in enumerate(argv[:-1]) if arg in {"-m", "--model"}
        ]
        efforts = (
            [argv[i + 1] for i, arg in enumerate(argv[:-1]) if arg == "--effort"]
            if is_thread
            else [
                argv[i + 1].split("=", 1)[1].strip("\"'")
                for i, arg in enumerate(argv[:-1])
                if arg in {"-c", "--config"}
                and argv[i + 1].startswith("model_reasoning_effort=")
            ]
        )
        if len(models) != 1 or len(efforts) != 1:
            raise RoundEvidenceError(
                f"{entry.label} launch must pin model and effort exactly once; {next_step(ROUTE_DECLARE)}"
            )
        pair = (models[0], efforts[0])
    if entry.pair_source == "arguments" and pair[1] is None:
        from tools.launch_preconditions import advisory_model_takes_no_effort

        if isinstance(pair[0], str):
            if "model_evidence" in call:
                from tools.claude_models import models as observed_models

                try:
                    if observed_models(call["model_evidence"]).get(pair[0]) == (None,):
                        return pair[0], None
                except ValueError as error:
                    detail, route = untail(error, ROUTE_DECLARE)
                    raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
            elif advisory_model_takes_no_effort(pair[0]):
                return pair[0], None
    if any(not isinstance(value, str) or not value for value in pair):
        raise RoundEvidenceError(
            f"ROUTING_EXPLICIT_PAIR_REQUIRED: launch call has no explicit model/effort pair; {next_step(ROUTE_DECLARE)}"
        )
    return str(pair[0]), str(pair[1])


def launch_degradation_reason(call: Mapping[str, Any]) -> str | None:
    """Read one wrapper flag without letting transported evidence rewrite it."""

    entry = registered_runtime(call.get("runtime"))
    if entry.pair_source in {"arguments", "swarm"}:
        # Neither a Claude call nor an agy swarm member has a wrapper argv.
        return None
    argv = call.get("argv", [])
    if not isinstance(argv, list) or not all(isinstance(arg, str) for arg in argv):
        raise RoundEvidenceError(
            f"{entry.label} call must carry its exact argv; {next_step(ROUTE_DECLARE)}"
        )
    values = [
        argv[index + 1]
        for index, arg in enumerate(argv[:-1])
        if arg == "--degradation-reason"
    ]
    if argv[-1:] == ["--degradation-reason"] or len(values) > 1:
        raise RoundEvidenceError(
            f"{entry.label} launch must carry at most one complete degradation reason; {next_step(ROUTE_DECLARE)}"
        )
    transported = call.get("degradation_reason")
    if values and transported is not None and transported != values[0]:
        raise RoundEvidenceError(
            f"{entry.label} degradation reason differs from the launch argv; {next_step(ROUTE_DECLARE)}"
        )
    reason = values[0] if values else transported
    if reason is not None and (not isinstance(reason, str) or not reason.strip()):
        raise RoundEvidenceError(
            f"{entry.label} degradation reason must be non-empty text; {next_step(ROUTE_DECLARE)}"
        )
    return reason


def read_calls(
    path: Path, *, retained_toolkit: Path | None = None
) -> list[Mapping[str, Any]]:
    """Admit transported --calls only with the launcher's recorded argv.

    `launch_pair` and `declare` also serve in-process callers; this is the file
    admission boundary used by both the CLI and the launcher before dispatch.
    The native rollout remains the independent evidence of what was accepted.
    """
    calls = json.loads(path.read_text())
    if not isinstance(calls, list) or not all(isinstance(c, dict) for c in calls):
        raise RoundEvidenceError(
            f"launch calls must be an array of objects; {next_step(ROUTE_DECLARE)}"
        )
    for call in calls:
        entry = registered_runtime(call.get("runtime"))
        if call.get("transport") == "native":
            from tools import codex_native

            codex_native.validate_call(call)
            continue
        if entry.pair_source in {"arguments", "swarm"}:
            # No launcher argv to admit: a Claude transcript or an agy collection
            # record proves the pair at admission.
            continue
        recorded = call.get("launcher")
        if not isinstance(recorded, dict) or recorded.get("argv") != call.get("argv"):
            raise RoundEvidenceError(
                f"{entry.label} calls require the launcher's own recorded argv; {next_step(ROUTE_DECLARE)}"
            )
        argv = call.get("argv")
        binary = recorded.get("binary")
        if (
            not isinstance(argv, list)
            or len(argv) < 2
            or not all(isinstance(a, str) for a in argv)
            or not isinstance(binary, str)
            or not Path(binary).is_absolute()
            or not recorded.get("version")
        ):
            raise RoundEvidenceError(
                f"launcher record lacks absolute binary, version or argv; {next_step(ROUTE_DECLARE)}"
            )
        fresh_runtime = recorded.get("execution_runtime")
        if (
            isinstance(fresh_runtime, Mapping)
            and fresh_runtime.get("transport") == "fresh-app-server-stdio"
        ):
            from tools.codex_runtime import require_catalogue_runtime

            catalogue = json.loads(Path(call["catalogue"]).read_text())
            require_catalogue_runtime(catalogue, fresh_runtime)
            if (
                fresh_runtime.get("binary") != binary
                or fresh_runtime.get("version") != recorded["version"]
            ):
                raise RoundEvidenceError(
                    f"launcher differs from catalogue execution runtime; {next_step(ROUTE_DECLARE)}"
                )
        elif Path(binary).name != entry.binary_name:
            from tools.launch_preconditions import require_installed_cli_observation

            require_installed_cli_observation(recorded)
        if recorded.get("route") == "exec":
            valid = argv[:2] == [binary, "exec"]
        elif recorded.get("route") == "app-server" and entry.thread_client:
            client = Path(__file__).with_name(entry.thread_client)
            if retained_toolkit is not None:
                binding = call.get("dispatch_payload_binding", {})
                if call.get("provenance") != "verification" or binding.get(
                    "toolkit_root"
                ) != str(retained_toolkit.resolve()):
                    raise RoundEvidenceError(
                        f"retained launch is not bound to its original toolkit; {next_step(ROUTE_DECLARE)}"
                    )
                client = retained_toolkit / "tools" / entry.thread_client
            valid = (
                Path(argv[0]).is_absolute()
                and Path(argv[1]).resolve() == client.resolve()
            )
        else:
            valid = False
        if not valid:
            raise RoundEvidenceError(
                f"recorded argv differs from the resolved launch route; {next_step(ROUTE_DECLARE)}"
            )
        launch_pair(call)
        reason = launch_degradation_reason(call)
        if recorded.get("degradation_reason") != reason:
            raise RoundEvidenceError(
                f"recorded {entry.label} degradation reason differs from the launch; {next_step(ROUTE_DECLARE)}"
            )
    for call in calls:
        if call.get("agent") is not None and not isinstance(
            call.get("writer_dispatch"), dict
        ):
            raise RoundEvidenceError(
                f"WRITER_TEST_SCOPE: transported writer call requires writer_dispatch; {next_step(ROUTE_DECLARE)}"
            )
    return list(calls)


def wave_card_subset(
    agents: Sequence[tier.PlanAgent],
    cards: Sequence[str] | None,
    wave: int,
    closed: Mapping[str, str] | None = None,
) -> list[tier.PlanAgent]:
    """Keep selected cards in plan order. A sibling closure must name an owned card in this wave."""
    if cards is None:
        if closed:
            raise RoundEvidenceError(
                f"closed-by requires an explicit card subset; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
            )
        return list(agents)
    wanted = {tier.normalise_card(card) for card in cards}
    if not wanted:
        raise RoundEvidenceError(
            f"card subset names no card; {next_step(ROUTE_PLAN_ADMISSION_CARDS)}"
        )
    closed_norm = {
        tier.normalise_card(card): tier.normalise_card(sibling)
        for card, sibling in (closed or {}).items()
    }
    stray = sorted(set(closed_norm) - wanted)
    if stray:
        raise RoundEvidenceError(
            f"closed-by names cards outside the subset: {stray}; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
        )
    owned = {tier.normalise_card(card) for agent in agents for card in agent.cards}
    direct = wanted - set(closed_norm)
    missing = sorted(direct - owned)
    if missing:
        raise RoundEvidenceError(
            f"card subset names cards outside wave {wave}: {missing}; {next_step(ROUTE_PLAN_ADMISSION_CARDS)}"
        )
    unresolved = sorted(set(closed_norm.values()) - owned)
    if unresolved:
        raise RoundEvidenceError(
            f"closed-by sibling not owned in wave {wave}: {unresolved}; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
        )
    reached = direct | set(closed_norm.values())
    return [
        replace(
            agent,
            cards=tuple(
                card for card in agent.cards if tier.normalise_card(card) in reached
            ),
        )
        for agent in agents
        if reached & {tier.normalise_card(card) for card in agent.cards}
    ]


def parse_closed_by(values: Sequence[str]) -> dict[str, str]:
    """Parse repeated ``CARD=SIBLING`` entries naming a card closed without a writer."""
    closed: dict[str, str] = {}
    for value in values:
        if value.count("=") != 1:
            raise RoundEvidenceError(
                f"malformed --closed-by entry: {value!r}; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
            )
        raw_card, raw_sibling = value.split("=", 1)
        card, sibling = raw_card.strip(), raw_sibling.strip()
        if not card or not sibling:
            raise RoundEvidenceError(
                f"malformed --closed-by entry: {value!r}; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
            )
        if card in closed:
            raise RoundEvidenceError(
                f"card closed by more than one sibling: {card!r}; {next_step(ROUTE_COLLECT_CLOSED_BY)}"
            )
        closed[card] = sibling
    return closed


def parse_integration_repairs(
    values: Sequence[str] | Mapping[str, str],
) -> dict[str, str]:
    """Parse and validate exact ``PATH=REASON`` integration repair records.

    A path declaration alone cannot admit bytes: every repair carries a reason
    whose stripped value is nonempty, so silence is not a valid record.  The
    mapping form is the direct-Python equivalent of the repeatable CLI flag.
    """
    pairs: list[tuple[str, str]]
    if isinstance(values, Mapping):
        pairs = list(values.items())
    else:
        pairs = []
        for value in values:
            if "=" not in value:
                raise RoundEvidenceError(
                    f"malformed --integration-repair entry: {value!r}; {next_step(ROUTE_COLLECT_INTEGRATION)}"
                )
            raw_path, raw_reason = value.split("=", 1)
            pairs.append((raw_path, raw_reason))
    repairs: dict[str, str] = {}
    for raw_path, raw_reason in pairs:
        if not isinstance(raw_path, str) or not isinstance(raw_reason, str):
            raise RoundEvidenceError(
                f"integration repair path and reason must be text; {next_step(ROUTE_COLLECT_INTEGRATION)}"
            )
        path, reason = raw_path.strip(), raw_reason.strip()
        if not path:
            raise RoundEvidenceError(
                f"integration repair requires a nonempty path; {next_step(ROUTE_COLLECT_INTEGRATION)}"
            )
        if not reason:
            raise RoundEvidenceError(
                f"integration repair for {path!r} requires a nonempty reason; {next_step(ROUTE_COLLECT_INTEGRATION)}"
            )
        if Path(path).is_absolute() or ".." in Path(path).parts:
            raise RoundEvidenceError(
                f"integration repair escapes the target repository; {next_step(ROUTE_COLLECT_INTEGRATION)}"
            )
        if path in repairs:
            raise RoundEvidenceError(
                f"integration repair path declared more than once: {path!r}; {next_step(ROUTE_COLLECT_INTEGRATION)}"
            )
        repairs[path] = reason
    return repairs


def _resumed_by_act(
    root: Path, guide: Path, feedback: object, verification: str | None
) -> bool:
    """Whether *feedback* is a pre-verify act resuming the attempt *verification* fed.

    That round reserves under the act, still fed by the stopped attempt's own
    head (`none` for a guide's first attempt).
    """
    from tools import inner_redispatch

    try:
        act = inner_redispatch.resumed_act(
            root, guide.resolve().relative_to(root.resolve()).as_posix(), feedback
        )
    except inner_redispatch.InnerRedispatchError as error:
        detail, route = untail(error, ROUTE_DECLARE_REPAIR)
        raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
    return act is not None and canonical_ref(act["feedback"]) == canonical_ref(
        verification or "none"
    )


def writer_budget_scope(
    root: Path, guide: Path, identity: str, request: object, verification: str | None
) -> None:
    """Check a writer's budget before prepare reserves and again in declare."""
    if not isinstance(request, Mapping):
        return
    from tools import inner_redispatch

    feedback = request.get("feedback")
    eff_first_pass = (
        verification is None
        and isinstance(feedback, str)
        and inner_redispatch.eff_replan_feedback(
            root,
            guide.resolve().relative_to(root.resolve()).as_posix(),
            identity,
            feedback,
        )
    )
    if (
        request.get("feedback") != (verification or "initial")
        and not eff_first_pass
        and not _resumed_by_act(root, guide, feedback, verification)
    ):
        message = "INNER_REDISPATCH: feedback differs from the admitted attempt"
        if verification is None and isinstance(feedback, str) and feedback != "initial":
            message += (
                f"; a verification feedback launches with --verification {feedback}"
            )
        raise RoundEvidenceError(f"{message}; {next_step(ROUTE_DECLARE_REPAIR)}")
    if request.get("kind") not in {"planned", "repair"}:
        raise RoundEvidenceError(
            f"INNER_REDISPATCH: card writers require planned or repair scope; {next_step()}"
        )


def _swarm_writer_routing(
    guide: Path,
    agent: tier.PlanAgent,
    call: Mapping[str, Any],
    pair: tuple[str, str | None],
    contract: str | None,
) -> dict[str, Any]:
    """An agy writer's routing: its Claude pair, admitted as a Claude writer's is,
    and the plan member whose model is that pair's one translation.

    The Claude half is Step 2's resolution with its model evidence; the agy half
    is the member of the swarm plan the call names, re-resolved against the
    `agy models` listing the call carries.
    """

    from tools import agy_models, claude_models
    from tools.delegated_routing import RoutingRefusal, validate_request
    import time

    swarm = call["swarm"]
    claude = swarm.get("claude")
    claude_model = claude.get("model") if isinstance(claude, Mapping) else None
    claude_effort = claude.get("effort") if isinstance(claude, Mapping) else None
    if not isinstance(claude_model, str):
        raise RoundEvidenceError(
            f"SWARM_PAIR_SOURCE: an agy writer call has no Claude pair; {next_step(ROUTE_DECLARE)}"
        )
    try:
        routing = validate_request(
            guide=guide,
            cards=agent.cards,
            tier=str(agent.assigned_tier),
            profile=agent.start_profile,
            model=claude_model,
            effort=claude_effort,
            call=call,
            contract=contract or read_runtime_contract(),
        )
        proof = call.get("model_evidence")
        claude_models.require_pair(
            claude_model, claude_effort, proof, at=time.time() * 1000
        )
    except (RoutingRefusal, ValueError) as error:
        detail, route = untail(error, ROUTE_DECLARE)
        raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
    try:
        listing = agy_models.listing_text(Path(str(call.get("catalogue"))))
        translated = agy_models.resolve(claude_model, claude_effort or "", listing)
        plan, _digest = agy_models.load_plan(Path(str(swarm.get("plan"))))
    except (OSError, agy_models.AgyModelRefusal) as error:
        detail, route = untail(error, ROUTE_DECLARE)
        raise RoundEvidenceError(
            f"SWARM_PAIR_SOURCE: {detail}; {next_step(route)}"
        ) from error
    if translated != pair[0]:
        raise RoundEvidenceError(
            f"SWARM_PAIR_DISAGREES: {claude_model}/{claude_effort} translates to "
            f"{translated}, not the call's {pair[0]}; {next_step(ROUTE_DECLARE)}"
        )
    member = next(
        (
            entry
            for entry in plan.get("members") or ()
            if isinstance(entry, Mapping) and entry.get("name") == swarm.get("member")
        ),
        None,
    )
    if (
        plan.get("role") != "writer"
        or member is None
        or member.get("model") != pair[0]
        or member.get("add_brief") != swarm.get("add_brief")
    ):
        raise RoundEvidenceError(
            f"SWARM_PAIR_SOURCE: member {swarm.get('member')!r} of the writer plan "
            f"{swarm.get('plan')} does not launch this call's brief at {pair[0]}; {next_step(ROUTE_DECLARE)}"
        )
    return {
        **routing,
        "requested_model": pair[0],
        "requested_effort": pair[1],
        "claude": {"model": claude_model, "effort": claude_effort},
        "model_evidence": proof,
    }


def declare(
    guide: Path,
    wave: int,
    calls: Sequence[Mapping[str, Any]],
    output: Path,
    cards: Sequence[str] | None = None,
    *,
    measurement_repairs: str | None = None,
    verification: str | None = None,
    attempt_context: Path | None = None,
    contract: str | None = None,
    budget_amendments: Sequence[str] = (),
) -> dict[str, Any]:
    """Write the pre-launch resolution and record re-derivable Codex calibration where applicable."""
    guide_text = guide.read_text()
    if attempt_context is not None and verification is None:
        raise RoundEvidenceError(
            f"attempt context requires exact repair verification; {next_step(ROUTE_DECLARE_REPAIR)}"
        )
    if measurement_repairs is not None or verification is not None:
        root = Path(git(guide.parent, "rev-parse", "--show-toplevel").decode().strip())
        guide_text = repair_guide_text(
            root, guide, measurement_repairs, verification, wave=wave, cards=cards
        )
        if verification is not None:
            repair_dispatch_context(
                root,
                guide.resolve().relative_to(root).as_posix(),
                verification,
                measurement_repairs,
                cards,
                attempt_context,
                budget_amendments=budget_amendments,
            )
    # Read the final cards again at launch: a reviewer may have expanded Scope
    # after the execution plan was composed. Reuse the editable-plan admission
    # rather than waiting for the writer's already-produced bytes to be refused.
    admission = plan_admission(guide_text, wave, cards)
    if admission["refusals"]:
        refusal = admission["refusals"][0]
        message = refusal["reading"]
        # A committed guide runs each overlapping agent as its own --cards run;
        # one whose plan omits a scoped path is corrected by a successor guide.
        route = ROUTE_DECLARE_CARDS
        if refusal["schema"] != PLAN_OWNERSHIP_OVERLAP_SCHEMA:
            message = (
                "guide plan does not admit every path its final cards require: "
                + message
            )
            route = ROUTE_SUCCESSOR_GUIDE
        raise OwnershipRefusal(f"{message}; {next_step(route)}", refusal)
    if "## Measurement corrections" in guide_text:
        root = Path(git(guide.parent, "rev-parse", "--show-toplevel").decode().strip())
        defects = measurement_correction_errors(
            root, guide.resolve().relative_to(root).as_posix(), guide_text
        )
        if defects:
            corrections, next_route = untail(defects, ROUTE_SUCCESSOR_GUIDE)
            raise RoundEvidenceError(f"{corrections}; {next_step(next_route)}")
    plan = [agent for agent in tier.read_plan(guide_text) if agent.wave == wave]
    plan = wave_card_subset(plan, cards, wave)
    if not plan or {agent.name for agent in plan} != {
        call.get("agent") for call in calls
    }:
        raise RoundEvidenceError(
            f"launch calls do not cover the card subset exactly; {next_step(ROUTE_DECLARE_CARDS)}"
            if cards is not None
            else f"launch calls do not cover the guide wave exactly; retry with --cards <card ids> to declare only the affected agents; {next_step(ROUTE_DECLARE_CARDS)}"
        )
    if len(calls) != len(plan):
        raise RoundEvidenceError(f"duplicate launch call; {next_step(ROUTE_DECLARE)}")
    native_calls = [call for call in calls if call.get("transport") == "native"]
    if native_calls:
        from tools import codex_native

        root = Path(git(guide.parent, "rev-parse", "--show-toplevel").decode().strip())
        bases = {call["writer_dispatch"]["base"] for call in native_calls}
        if len(bases) != 1:
            raise RoundEvidenceError(
                f"CODEX_NATIVE_HEAD: native calls differ in base; {next_step(ROUTE_DECLARE)}"
            )
        codex_native.admit_workspace(
            root,
            bases.pop(),
            {
                call["agent"]: call["writer_dispatch"]["test_scope"]["owned_files"]
                for call in native_calls
            },
        )
    agents = []
    contract_text: str | None = contract
    for agent in plan:
        call = next(call for call in calls if call["agent"] == agent.name)
        if agent.assigned_tier is None or not agent.cards:
            raise RoundEvidenceError(
                f"agent has no single assigned tier or cards; {next_step(ROUTE_SUCCESSOR_GUIDE)}"
            )
        # A writer call is an implementation launch; a role label chooses no rung.
        role = call.get("task_class", "implementation")
        if role != "implementation":
            raise RoundEvidenceError(
                f"ROUTING_ROLE_INVALID: a writer call is an implementation launch, not {role!r}; {next_step(ROUTE_DECLARE)}"
            )
        calibration: dict[str, str] | None = None
        # A declaration is an implementation launch, so the capability floor is
        # read here: the entry it returns is what routes every branch below.
        entry = admit_capability(call.get("runtime"), "implementation")
        from tools.delegated_routing import RoutingRefusal, executor_choice_proof

        try:
            executor_choice = executor_choice_proof(
                guide=guide, tier=agent.assigned_tier, call=call
            )
        except RoutingRefusal as error:
            detail, next_route = untail(error, ROUTE_DECLARE)
            raise RoundEvidenceError(f"{detail}; {next_step(next_route)}") from error
        model, effort = writer_launch_pair(call)
        routing: dict[str, Any] = {"requested_model": model, "requested_effort": effort}
        if entry.runtime_family == "claude":
            from tools.delegated_routing import RoutingRefusal, validate_request

            try:
                routing = validate_request(
                    guide=guide,
                    cards=agent.cards,
                    tier=agent.assigned_tier,
                    profile=agent.start_profile,
                    model=model,
                    effort=effort,
                    call=call,
                    contract=contract_text or read_runtime_contract(),
                )
            except RoutingRefusal as error:
                detail, next_route = untail(error, ROUTE_DECLARE)
                raise RoundEvidenceError(
                    f"{detail}; {next_step(next_route)}"
                ) from error
            from tools import claude_models
            import time

            try:
                proof = call.get("model_evidence")
                claude_models.require_pair(model, effort, proof, at=time.time() * 1000)
                routing["model_evidence"] = proof
            except ValueError as error:
                detail, next_route = untail(error, ROUTE_DECLARE)
                raise RoundEvidenceError(
                    f"{detail}; {next_step(next_route)}"
                ) from error
        elif entry.pair_source == "swarm":
            routing = _swarm_writer_routing(
                guide, agent, call, (model, effort), contract_text
            )
        resolution_reason: str | None = None
        if executor_choice is not None:
            routing["executor_choice"] = executor_choice
        if call.get("transport") == "native":
            from tools import codex_native

            root = Path(
                git(guide.parent, "rev-parse", "--show-toplevel").decode().strip()
            )
            catalogue = codex_native.validate_call(call, root)
            contract_text = contract_text or read_runtime_contract()
            routing["native_contract_sha256"] = hashlib.sha256(
                contract_text.encode()
            ).hexdigest()
            if call.get("routing_retry") is not None:
                from tools.delegated_routing import RoutingRefusal, codex_retry

                scope = call.get("writer_dispatch", {}).get("test_scope", {})
                retry_cards = (
                    scope.get("cards", []) if isinstance(scope, Mapping) else []
                )
                try:
                    rung_tier, rung_profile, *retry_pair = codex_retry(
                        tier=agent.assigned_tier,
                        profile=agent.start_profile,
                        cards=retry_cards,
                        retry=call["routing_retry"],
                        catalogue=catalogue,
                        contract=contract_text,
                    )
                except RoutingRefusal as error:
                    detail, next_route = untail(error, ROUTE_DECLARE)
                    raise RoundEvidenceError(
                        f"{detail}; {next_step(next_route)}"
                    ) from error
                if (model, effort) != tuple(retry_pair):
                    raise RoundEvidenceError(
                        f"ROUTING_RUNG_MISMATCH: native retry pair {model}/{effort} "
                        f"differs from {rung_tier}/{rung_profile} "
                        f"({retry_pair[0]}/{retry_pair[1]}); {next_step(ROUTE_DECLARE)}"
                    )
                routing["routing_retry"] = dict(call["routing_retry"])
                resolution_reason = (
                    f"retry: {model}/{effort} from {rung_tier}/{rung_profile} after "
                    f"a failed {agent.assigned_tier}/{agent.start_profile} launch"
                )
            else:
                resolved = resolve_codex_pair(
                    agent.assigned_tier,
                    agent.start_profile,
                    catalogue,
                    transport="native",
                    contract=contract_text,
                )
                if (model, effort) != resolved:
                    raise RoundEvidenceError(
                        f"NATIVE_PAIR_DISAGREES: {model}/{effort} differs from {resolved}; {next_step(ROUTE_DECLARE)}"
                    )
                resolution_reason = f"resolved native: {model}/{effort} from {agent.assigned_tier}/{agent.start_profile}"
        elif entry.catalogue_probe is not None and entry.pair_source != "swarm":
            if effort is None:
                raise RoundEvidenceError(
                    f"launch call has no explicit model/effort pair; {next_step(ROUTE_DECLARE)}"
                )
            catalogue_bytes = Path(call["catalogue"]).read_bytes()
            catalogue = json.loads(catalogue_bytes)
            if contract_text is None:
                contract_text = read_runtime_contract()
            resolved_model, resolved_effort = resolve_delegated_pair(
                entry.name,
                agent.assigned_tier,
                agent.start_profile,
                catalogue,
                contract=contract_text,
            )
            recorded = call.get("launcher")
            version = (
                installed_codex_version(Path(recorded["binary"]))
                if recorded
                else installed_codex_version()
            )
            if recorded and version != recorded["version"]:
                raise RoundEvidenceError(
                    f"recorded {entry.label} version changed before dispatch; {next_step(ROUTE_DECLARE)}"
                )
            codex_preflight(version, catalogue, resolved_model, resolved_effort)
            reason = launch_degradation_reason(call)
            if call.get("routing_retry") is not None:
                from tools.delegated_routing import RoutingRefusal, codex_retry

                try:
                    rung_tier, rung_profile, *retried = codex_retry(
                        tier=agent.assigned_tier,
                        profile=agent.start_profile,
                        cards=agent.cards,
                        retry=call["routing_retry"],
                        catalogue=catalogue,
                        contract=contract_text,
                    )
                except RoutingRefusal as error:
                    detail, next_route = untail(error, ROUTE_DECLARE)
                    raise RoundEvidenceError(
                        f"{detail}; {next_step(next_route)}"
                    ) from error
                if [model, effort] != retried:
                    raise RoundEvidenceError(
                        f"ROUTING_RUNG_MISMATCH: a failed {agent.assigned_tier}/"
                        f"{agent.start_profile} launch retries once on "
                        f"{'/'.join(retried)}, not {model}/{effort}; {next_step(ROUTE_DECLARE)}"
                    )
                codex_preflight(version, catalogue, model, effort)
                routing["routing_retry"] = dict(call["routing_retry"])
                resolution_reason = (
                    f"retry: {model}/{effort} from {rung_tier}/{rung_profile} after "
                    f"a failed {agent.assigned_tier}/{agent.start_profile} launch"
                )
                calibration = codex_launch_calibration(
                    tier=rung_tier,
                    profile=rung_profile,
                    model=model,
                    effort=effort,
                    contract=contract_text,
                    catalogue=catalogue_bytes,
                )
            elif (model, effort) == (resolved_model, resolved_effort):
                resolution_reason = (
                    f"resolved: {model}/{effort} from "
                    f"{agent.assigned_tier}/{agent.start_profile}"
                )
                calibration = codex_launch_calibration(
                    tier=agent.assigned_tier,
                    profile=agent.start_profile,
                    model=model,
                    effort=effort,
                    contract=contract_text,
                    catalogue=catalogue_bytes,
                )
            elif reason is None:
                raise RoundEvidenceError(
                    "DELEGATED_PAIR_DISAGREES: executed "
                    f"{model}/{effort} differs from resolved "
                    f"{resolved_model}/{resolved_effort} for "
                    f"{agent.assigned_tier}/{agent.start_profile}; {next_step(ROUTE_DECLARE)}"
                )
            else:
                from tools.delegated_routing import RoutingRefusal, override_proof

                try:
                    routing["routing_override"] = override_proof(
                        guide=guide,
                        cards=agent.cards,
                        role="implementation",
                        model=model,
                        effort=effort,
                        reference=call.get("routing_override"),
                    )
                except RoutingRefusal as error:
                    detail, next_route = untail(error, ROUTE_DECLARE)
                    raise RoundEvidenceError(
                        f"{detail}; {next_step(next_route)}"
                    ) from error
                codex_preflight(version, catalogue, model, effort)
                resolution_reason = f"degraded: {reason}"
        stated = call.get("resolution_reason")
        if resolution_reason is None and stated is not None:
            # A Claude writer's pair comes from the contract; a within-row
            # alternative carries the named reason it was chosen for.
            if not isinstance(stated, str) or not stated.strip():
                raise RoundEvidenceError(
                    f"launch call resolution reason is empty; {next_step(ROUTE_DECLARE)}"
                )
            resolution_reason = stated.strip()
        if not call.get("record"):
            raise RoundEvidenceError(
                f"launch call lacks runtime or native record path; {next_step(ROUTE_DECLARE)}"
            )
        if call.get("workflow_executor"):
            from tools import workflow_codex

            spec = workflow_codex.validate_stages(call, guide_text, wave, cards)
            if spec["calibration"] != calibration:
                raise RoundEvidenceError(
                    f"LAUNCH_CALIBRATION_UNBOUND: executor stdin differs from declared calibration; {next_step(ROUTE_DECLARE)}"
                )
        agents.append(
            {
                "agent": agent.name,
                "record": Path(call["record"]).name,
                "runtime": call["runtime"],
                "assigned_tier": agent.assigned_tier,
                "start_profile": agent.start_profile,
                "declared_model": model,
                "declared_effort": effort,
                **routing,
                **(
                    {"resolution_reason": resolution_reason}
                    if resolution_reason is not None
                    else {}
                ),
                **({"launcher": call["launcher"]} if "launcher" in call else {}),
                **({"calibration": calibration} if calibration is not None else {}),
                **(
                    {
                        "workflow_executor": call["workflow_executor"],
                        "workflow_stages": call["workflow_stages"],
                    }
                    if call.get("workflow_executor")
                    else {}
                ),
                **(
                    {"native_call": dict(call)}
                    if call.get("transport") == "native"
                    else {}
                ),
            }
        )
    from tools import wave_driver

    # A launched prompt may end with its calibration binding; only the binding of
    # the calibration this declaration records is admitted, and the brief before
    # it is what the writer-call validation then compares with generated bytes.
    calibrations = {entry["agent"]: entry.get("calibration") for entry in agents}
    for call in calls:
        if "writer_dispatch" in call:
            admitted = call
            if isinstance(call.get("argv"), list):
                try:
                    admitted = {
                        **call,
                        "argv": unbind_launch_calibration(
                            call["argv"], calibrations.get(call.get("agent"))
                        ),
                    }
                except ValueError as error:
                    detail, next_route = untail(error, ROUTE_DECLARE)
                    raise RoundEvidenceError(
                        f"{detail}; {next_step(next_route)}"
                    ) from error
            try:
                wave_driver.validate_writer_call(
                    guide,
                    guide_text,
                    wave,
                    admitted,
                    cards=cards,
                    verification=root / verification
                    if verification is not None
                    else None,
                    measurement_repairs=measurement_repairs,
                )
            except wave_driver.WaveDriverError as error:
                detail, next_route = untail(error, ROUTE_DECLARE)
                raise RoundEvidenceError(
                    f"{detail}; {next_step(next_route)}"
                ) from error
    from tools import inner_redispatch

    budget_request = inner_redispatch.calls_budget(calls)
    native_cost_records: dict[str, str] | None = None
    if output.exists():
        raise FileExistsError(
            f"declaration already exists: {output}; {next_step(ROUTE_DECLARE)}"
        )
    if not output.parent.is_dir():
        raise RoundEvidenceError(
            f"declaration output must be new in an existing directory before budget reservation; {next_step(ROUTE_DECLARE)}"
        )
    try:
        identity = inner_redispatch.read_guide_identity(guide)
        budget_required = inner_redispatch.requires_budget(identity)
    except inner_redispatch.InnerRedispatchError as error:
        detail, next_route = untail(error, ROUTE_DECLARE)
        raise RoundEvidenceError(f"{detail}; {next_step(next_route)}") from error
    if budget_request is not None or budget_required:
        root = Path(git(guide.parent, "rev-parse", "--show-toplevel").decode().strip())
        writer_budget_scope(root, guide, identity, budget_request, verification)
        # The reservation was committed before the wave base was read, so the
        # base is that commit: declaration reads it and never reserves again.
        bases = {
            dispatch.get("base")
            for call in calls
            if isinstance(dispatch := call.get("writer_dispatch"), Mapping)
        } or {git(root, "rev-parse", "HEAD").decode().strip()}
        if len(bases) != 1 or not isinstance(base := next(iter(bases)), str):
            raise RoundEvidenceError(
                f"INNER_REDISPATCH: one wave's writers start from one reserved base; {next_step(ROUTE_DECLARE)}"
            )
        try:
            reservation = inner_redispatch.reserved_at(
                root,
                base,
                budget_request,
                guide=guide.resolve().relative_to(root).as_posix(),
                wave=wave,
                agents=[agent.name for agent in plan],
            )
            if isinstance(budget_request, Mapping) and "recovery" in budget_request:
                wave_driver.validate_recovery_selection(
                    root, output.parent.parent, guide, wave, budget_request, plan
                )
        except (
            inner_redispatch.InnerRedispatchError,
            wave_driver.WaveDriverError,
        ) as error:
            detail, next_route = untail(error, ROUTE_DECLARE)
            raise RoundEvidenceError(f"{detail}; {next_step(next_route)}") from error
        if native_calls:
            # The shared checkout's writers re-read this committed reservation
            # at their start; its event identity binds the exact row.
            native_cost_records = {reservation[0]: reservation[1]}
    payload: dict[str, Any] = {
        "schema": tier.RESOLUTION_SCHEMA,
        "guide": str(guide),
        "agents": agents,
    }
    if native_cost_records is not None:
        payload["native_cost_records"] = native_cost_records
    # One code-owned write instant; set mtime to that same instant rather than
    # deriving a convenient timestamp from a launch that already happened.
    with output.open("x", encoding="utf-8") as stream:
        instant = datetime.now(UTC)
        payload["declared_at"] = instant.isoformat()
        stream.write(canonical_json(payload))
    os.utime(output, (instant.timestamp(), instant.timestamp()))
    return payload


def start_native(
    root: Path, declaration: Path, agent: str, *, continue_admission: bool = False
) -> dict[str, Any]:
    """Admit a native writer's first start or continue its retained admission."""
    from tools import codex_native, inner_redispatch, wave_driver, writer_checks

    declaration_bytes = declaration.read_bytes()
    declaration_sha256 = hashlib.sha256(declaration_bytes).hexdigest()
    payload = json.loads(declaration_bytes)
    calls = [entry["native_call"] for entry in payload["agents"]]
    selected = [call for call in calls if call.get("agent") == agent]
    if len(selected) != 1:
        raise RoundEvidenceError(
            f"CODEX_NATIVE_OWNERSHIP: agent is not uniquely declared; {next_step(ROUTE_DECLARE)}"
        )
    call = selected[0]
    dispatch = call["writer_dispatch"]
    task_name = call["arguments"]["task_name"]
    base = dispatch["base"]
    brief = Path(dispatch["brief"])
    admission_path = writer_checks.ledger_path(brief, agent).with_suffix(
        ".start-native.jsonl"
    )

    def append(row: Mapping[str, Any]) -> None:
        admission_path.parent.mkdir(parents=True, exist_ok=True)
        with admission_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, sort_keys=True) + "\n")

    def admission_row(mode: str, decision: str, **extra: Any) -> dict[str, Any]:
        return {
            "mode": mode,
            "decision": decision,
            "declaration_sha256": declaration_sha256,
            "agent": agent,
            "task_name": task_name,
            "dispatch": dispatch,
            "base": base,
            "head": inner_redispatch._git(root, "rev-parse", "HEAD").strip(),
            "time": datetime.now(UTC).isoformat(),
            **extra,
        }

    try:
        calls_by_agent: dict[str, list[str]] = {}
        bases = set()
        for declared_call in calls:
            codex_native.validate_call(declared_call, root)
            declared_dispatch = declared_call["writer_dispatch"]
            declared_brief = Path(declared_dispatch["brief"])
            expected = wave_driver.brief_instruction(
                str(declared_brief),
                hashlib.sha256(declared_brief.read_bytes()).hexdigest(),
                native=True,
            )
            if declared_call["arguments"]["message"] != expected:
                raise RoundEvidenceError(
                    f"CODEX_NATIVE_EVIDENCE: startup brief changed after declaration; {next_step(ROUTE_DECLARE)}"
                )
            name = declared_call["agent"]
            if name in calls_by_agent:
                raise RoundEvidenceError(
                    f"CODEX_NATIVE_OWNERSHIP: duplicate declared agent; {next_step(ROUTE_DECLARE)}"
                )
            calls_by_agent[name] = declared_dispatch["test_scope"]["owned_files"]
            bases.add(declared_dispatch["base"])
        if len(bases) != 1:
            raise RoundEvidenceError(
                f"CODEX_NATIVE_HEAD: native calls differ in base; {next_step(ROUTE_DECLARE)}"
            )

        history: list[dict[str, Any]] = []
        if admission_path.exists():
            try:
                history = [
                    json.loads(line)
                    for line in admission_path.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
            except (OSError, json.JSONDecodeError) as error:
                raise RoundEvidenceError(
                    f"CODEX_NATIVE_EVIDENCE: first-admission ledger is unreadable; {next_step()}"
                ) from error
        first_rows = [
            row
            for row in history
            if row.get("mode") == "first"
            and row.get("decision") == "proceed"
            and row.get("agent") == agent
            and row.get("declaration_sha256") == declaration_sha256
        ]
        if not continue_admission and first_rows:
            raise RoundEvidenceError(
                f"CODEX_NATIVE_EVIDENCE: this declaration already has a first admission; use --continue; {next_step(ROUTE_START_NATIVE_CONTINUE)}"
            )
        if continue_admission:
            identity = {
                "agent": agent,
                "task_name": task_name,
                "dispatch": dispatch,
                "base": base,
                "declaration_sha256": declaration_sha256,
            }
            matching = [
                row
                for row in first_rows
                if all(row.get(key) == value for key, value in identity.items())
            ]
            if len(matching) != 1:
                raise RoundEvidenceError(
                    f"CODEX_NATIVE_EVIDENCE: --continue requires the matching first admission; {next_step(ROUTE_START_NATIVE)}"
                )
            if inner_redispatch._git(root, "rev-parse", "HEAD").strip() != base:
                raise ValueError(
                    f"CODEX_NATIVE_HEAD: shared checkout differs from expected base; {next_step()}"
                )
            reserved = codex_native.admit_workspace(
                root,
                base,
                calls_by_agent,
                continuing_agent=agent,
                cost_records=payload.get("native_cost_records", {}),
            )
            append(admission_row("continue", "continue"))
            return {
                "decision": "continue",
                "agent": agent,
                "committed_cost_records": list(reserved),
            }

        reserved = codex_native.admit_workspace(
            root,
            base,
            calls_by_agent,
            starting_agent=agent,
            cost_records=payload.get("native_cost_records", {}),
        )
        append(admission_row("first", "proceed"))
        return {
            "decision": "proceed",
            "agent": agent,
            "committed_cost_records": list(reserved),
        }
    except (ValueError, OSError) as error:
        if continue_admission:
            append(admission_row("continue", "refuse", reason=str(error)))
        raise


def _protected_unadmitted_path(path: str) -> bool:
    name = PurePosixPath(path).name
    return bool(
        re.fullmatch(r".*-verify-report-.*\.md", name)
        or re.fullmatch(r"outcome-review-.*\.md", name)
        or ("terminal" in name.casefold() and "ledger" in name.casefold())
    )


def _capture_unadmitted(
    root: Path,
    expected_base: str,
    *,
    agent: str | None,
    runtime: str | None,
    record: Path | None,
    integration_owner: str | None,
    lost: str | None,
    decision: str,
) -> dict[str, Any]:
    from tools import cycle_fold, round_close

    if integration_owner or lost is not None:
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ROLE: --unadmitted cannot combine with --lost or --integration-owner; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    if not agent or runtime not in RUNTIME_REGISTRY:
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ROLE: a writer agent and runtime are required; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    try:
        admit_capability(runtime, "implementation")
    except (ValueError, ProtectedAdmissionError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ROLE: {detail}; {next_step(route)}"
        ) from error

    root = root.resolve()
    head = git(root, "rev-parse", "HEAD").decode().strip()
    try:
        act = _unadmitted_writer_act(root, decision)
    except RoundEvidenceError:
        raise
    except (OSError, ValueError, KeyError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ACT: {detail}; {next_step(route)}"
        ) from error
    if git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_RANGE: capture root must be clean; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )

    try:
        planned = {item.name: item for item in tier.read_plan(act["guide_text"])}
    except ValueError as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ROLE: {detail}; {next_step(route)}"
        ) from error
    plan_agent = planned.get(agent)
    if plan_agent is None:
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_ROLE: {agent!r} is not a writer agent in {act['guide']}; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    if sorted(act["cards"]) != sorted(plan_agent.cards):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_CARDS: act Cards differ from the named agent's guide plan; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )

    try:
        chain = cycle_fold.guide_chain(cycle_fold.read(root), act["guide_path"])
        if chain.head_unavailable:
            raise ValueError(chain.head_unavailable)
        round_base_source = chain.checks[-1].path if chain.checks else act["guide_path"]
        round_base = round_close._adding_commit(root, "HEAD", round_base_source)
    except (OSError, ValueError, KeyError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_RANGE: cannot derive the round base: {detail}; {next_step(route)}"
        ) from error

    commits = act["commits"]
    try:
        if not FULL_SHA.fullmatch(expected_base):
            raise ValueError("--expected-base must be a full lowercase commit SHA")
        if expected_base != round_base:
            raise ValueError(
                f"--expected-base {expected_base} differs from the derived round base {round_base}"
            )
        if not round_close._is_ancestor(root, round_base, head):
            raise ValueError("the derived round base is not an ancestor of HEAD")
        previous: str | None = None
        first_parent: str | None = None
        for commit in commits:
            parents = (
                git(root, "rev-list", "--parents", "-n", "1", commit).decode().split()
            )
            if len(parents) != 2:
                raise ValueError(f"commit {commit} is a merge or has no first parent")
            parent = parents[1]
            if first_parent is None:
                first_parent = parent
                if not round_close._is_ancestor(root, round_base, parent):
                    raise ValueError(
                        f"first parent {parent} is before round base {round_base}"
                    )
            elif parent != previous:
                raise ValueError(
                    f"commit {commit} is not the next first-parent commit after {previous}"
                )
            if commit == round_base or not round_close._is_ancestor(
                root, round_base, commit
            ):
                raise ValueError(
                    f"commit {commit} is not strictly above round base {round_base}"
                )
            if not round_close._is_ancestor(root, commit, head):
                raise ValueError(
                    f"commit {commit} is not an ancestor of capture HEAD {head}"
                )
            previous = commit
        if first_parent is None:
            raise ValueError("the act names no commits")
    except (OSError, ValueError, KeyError, RoundEvidenceError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_RANGE: {detail}; {next_step(route)}"
        ) from error

    try:
        guide_identity = round_close.canonical_ref(act["guide_path"])
        for report in (item for part in chain.rounds for item in part.reports):
            report_text = report.text
            report_guides = {
                round_close.canonical_ref(value.partition("#")[0])
                for value in round_close._report_guide_links(report_text)
            }
            if guide_identity in report_guides and any(
                deviation["card"] in act["cards"]
                for deviation in unadmitted_writer_deviations(report_text)
            ):
                raise RoundEvidenceError(
                    f"UNADMITTED_WRITER_REPEAT: this guide already has an unadmitted-writer deviation for an act card; {next_step()}"
                )
    except RoundEvidenceError:
        raise
    except (OSError, ValueError, KeyError) as error:
        detail, route = untail(error)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_REPEAT: {detail}; {next_step(route)}"
        ) from error

    sections = card_sections(act["guide_text"])
    if any(card not in sections for card in act["cards"]):
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_CARDS: act names a card absent from its guide; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
        )
    scope = sorted(
        {path for card in act["cards"] for path in card_scope_paths(sections[card])}
    )
    adopted = {item["path"]: item["reason"] for item in act["adopted_paths"]}
    changed_paths: set[str] = set()
    try:
        for commit in commits:
            commit_paths = (
                git(
                    root,
                    "diff-tree",
                    "--no-commit-id",
                    "--name-only",
                    "-r",
                    "--no-renames",
                    f"{commit}^1",
                    commit,
                )
                .decode()
                .splitlines()
            )
            for path in commit_paths:
                changed_paths.add(path)
                if _protected_unadmitted_path(path):
                    raise RoundEvidenceError(
                        f"UNADMITTED_WRITER_ROLE: commit {commit} changes protected evidence path {path}; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
                    )
                if outside_ownership(scope, [path]) and path not in adopted:
                    raise RoundEvidenceError(
                        f"UNADMITTED_WRITER_SCOPE: commit {commit} changes {path} outside the named cards' Scope and Adopted paths; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
                    )
        unused = sorted(set(adopted) - changed_paths)
        if unused:
            raise RoundEvidenceError(
                "UNADMITTED_WRITER_ACT: Adopted paths are not changed by the named commits: "
                + ", ".join(unused)
                + "; "
                + next_step(ROUTE_CAPTURE_UNADMITTED)
            )
        in_scope = sorted(
            set(adopted)
            & (
                set(scope)
                | {p for p in changed_paths if not outside_ownership(scope, [p])}
            )
        )
        if in_scope:
            raise RoundEvidenceError(
                "UNADMITTED_WRITER_ACT: Adopted paths must name only changed paths outside Scope: "
                + ", ".join(in_scope)
                + "; "
                + next_step(ROUTE_CAPTURE_UNADMITTED)
            )
        if any(_protected_unadmitted_path(path) for path in adopted):
            protected = sorted(
                path for path in adopted if _protected_unadmitted_path(path)
            )
            raise RoundEvidenceError(
                "UNADMITTED_WRITER_ROLE: protected evidence paths cannot be adopted: "
                + ", ".join(protected)
                + "; "
                + next_step(ROUTE_CAPTURE_UNADMITTED)
            )
    except RoundEvidenceError:
        raise
    except (OSError, ValueError, KeyError) as error:
        detail, route = untail(error, ROUTE_CAPTURE_UNADMITTED)
        raise RoundEvidenceError(
            f"UNADMITTED_WRITER_SCOPE: {detail}; {next_step(route)}"
        ) from error

    before, after = tree(root, first_parent), tree(root, commits[-1])
    entries = {
        path: after.get(path)
        for path in before.keys() | after.keys()
        if before.get(path) != after.get(path)
    }
    adopted_used = [
        {"path": item["path"], "reason": item["reason"]}
        for item in act["adopted_paths"]
        if item["path"] in changed_paths and outside_ownership(scope, [item["path"]])
    ]
    native_path, native_digest = "none", "none"
    if record is not None:
        try:
            native_path = str(record.resolve())
            native_digest = hashlib.sha256(record.read_bytes()).hexdigest()
        except OSError as error:
            raise RoundEvidenceError(
                f"UNADMITTED_WRITER_ACT: --record: {error}; {next_step(ROUTE_CAPTURE_UNADMITTED)}"
            ) from error
    owner_suffix = re.sub(
        r"[^A-Za-z0-9_.:@/-]+", "-", f"{decision.partition('#')[2]}:{agent}"
    )
    block = {
        "decision": decision,
        "guide": act["guide"],
        "cards": sorted(act["cards"]),
        "commits": commits,
        "native_record": native_path,
        "native_record_sha256": native_digest,
        "adopted_paths": adopted_used,
    }
    return {
        "agent": agent,
        "owner": f"unadmitted-writer:{owner_suffix}",
        "terminal_state": "complete",
        "expected_base": first_parent,
        "observed_head": commits[-1],
        "committed": True,
        "produced_entries": entries,
        "workspace": str(root.resolve()),
        "workspace_closeout": "retained-clean",
        "worktree_list": git(root, "worktree", "list", "--porcelain").decode(),
        "captured_at": datetime.now(UTC).isoformat(),
        "unadmitted_writer": block,
    }


def capture(
    root: Path,
    base: str,
    *,
    agent: str | None = None,
    runtime: str | None = None,
    record: Path | None = None,
    integration_owner: str | None = None,
    lost: str | None = None,
    unadmitted: str | None = None,
) -> dict[str, Any]:
    """Snapshot one writer's exact output at the current checkout state.

    The integration capture follows every orchestrator commit its delegation runs above, and another is owed before each admission-requiring delegation (a round with a verification and an outcome review takes two): the admission reader refuses a collection whose writer union is stale against the checkout's ``HEAD``.
    Native writer captures retain the pre-commit bytes; only integration is re-captured.

    *lost* declares a writer the host killed before any native return: its
    workspace must be clean at its expected base (its partial edits archived as
    a patch and discarded first), and the capture is ``blocked`` with no entries,
    which ``collect`` receipts as a bounded shutdown. An optional *record* is
    retained by digest, never read: a cut native record proves no terminal event.
    """
    if unadmitted is not None:
        return _capture_unadmitted(
            root,
            base,
            agent=agent,
            runtime=runtime,
            record=record,
            integration_owner=integration_owner,
            lost=lost,
            decision=unadmitted,
        )
    before = tree(root, base)
    native_ownership: list[str] | None = None
    head = git(root, "rev-parse", "HEAD").decode().strip()
    git(root, "merge-base", "--is-ancestor", base, head)
    dirty = bool(git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"))
    declared_loss: dict[str, str] | None = None
    if lost is not None:
        if integration_owner or not agent or runtime not in RUNTIME_REGISTRY:
            raise RoundEvidenceError(
                f"DECLARED_LOSS: a declared loss names its writer's agent and runtime; {next_step(ROUTE_CAPTURE_LOST)}"
            )
        if not lost.strip():
            raise RoundEvidenceError(
                f"DECLARED_LOSS: a declared loss states its reason; {next_step(ROUTE_CAPTURE_LOST)}"
            )
        admit_capability(runtime, "implementation")
        if dirty:
            raise RoundEvidenceError(
                f"DECLARED_LOSS_DIRTY: writer workspace {root} is not clean; archive "
                f"its partial edits as a patch and discard them before declaring the loss; {next_step(ROUTE_CAPTURE_LOST)}"
            )
        if head != base:
            raise RoundEvidenceError(
                f"DECLARED_LOSS_NOT_AT_BASE: writer workspace {root} holds commits "
                f"beyond its expected base {base} (HEAD {head}); {next_step(ROUTE_CAPTURE)}"
            )
        owner = "declared-loss:" + re.sub(r"[^A-Za-z0-9_.:@/-]+", "-", agent)
        state = "blocked"
        declared_loss = {"reason": lost.strip()}
        if record is not None:
            declared_loss["partial_record"] = str(record.resolve())
            declared_loss["partial_record_sha256"] = hashlib.sha256(
                record.read_bytes()
            ).hexdigest()
    elif integration_owner:
        if agent or dirty:
            raise RoundEvidenceError(
                f"integration capture requires its own clean committed action; {next_step(ROUTE_CAPTURE_INTEGRATION)}"
            )
        owner, state = integration_owner, "complete"
    if lost is None and (
        not integration_owner or runtime is not None or record is not None
    ):
        if (
            not (agent or integration_owner)
            or runtime is None
            or runtime not in RUNTIME_REGISTRY
            or record is None
        ):
            raise RoundEvidenceError(
                f"worker capture requires agent, runtime and native return; {next_step(ROUTE_CAPTURE)}"
            )
        # A capture reads what a writer implemented, so it is admitted as one.
        adapter = admit_capability(runtime, "implementation").adapter
        from tools import codex_native

        if runtime == "codex":
            native_rows = codex_native.rows(record)
            if native_rows[0].get("schema") == codex_native.BINDING:
                binding = native_rows[0]
                declaration = json.loads(Path(binding["declaration"]).read_text())
                call = next(
                    a["native_call"]
                    for a in declaration["agents"]
                    if a["agent"] == binding["agent"]
                )
                if agent != binding["agent"] or base != call["writer_dispatch"]["base"]:
                    raise RoundEvidenceError(
                        f"CODEX_NATIVE_HEAD: capture agent/base differs from declaration; {next_step(ROUTE_CAPTURE)}"
                    )
                codex_native.validate_call(call, root)
                native_ownership = call["writer_dispatch"]["test_scope"]["owned_files"]
                if head != base:
                    raise RoundEvidenceError(
                        "CODEX_NATIVE_HEAD: capture must precede commits; "
                        f"retain the original native capture; {next_step(ROUTE_COLLECT)}"
                    )
        writers = adapter.read_writers(record)["writers"]
        if runtime == "codex" and len(writers) > 1:  # bound children: provenance
            root_owner = adapter.launch_coordinates(record)["no_history_run_id"]
            writers = [row for row in writers if row["owner"] == root_owner]
        if len(writers) != 1:
            raise RoundEvidenceError(
                f"native return must identify exactly one terminal writer; {next_step(ROUTE_CAPTURE)}"
            )
        owner, state = writers[0]["owner"], writers[0]["terminal_state"]
        if integration_owner and owner != integration_owner:
            raise RoundEvidenceError(
                f"integration owner differs from native terminal record; {next_step(ROUTE_CAPTURE_INTEGRATION)}"
            )
    paths = git_changed_paths(root, base)
    if native_ownership is not None:
        # Shared native writers retain only their declared disjoint bytes. The
        # ordinary collection gate still rejects any path absent from the union.
        paths = {p for p in paths if not outside_ownership(native_ownership, [p])}
    entries: dict[str, str | None] = {}
    for relative in sorted(paths):
        parent = root
        blocked_by_symlink = False
        for component in PurePosixPath(relative).parts[:-1]:
            parent /= component
            if parent.is_symlink():
                # Git paths are leaves in the index/tree. A tracked descendant
                # below a replaced directory is deleted even when resolving
                # its filesystem path through the new symlink finds a file.
                blocked_by_symlink = True
                break
        if blocked_by_symlink:
            entries[relative] = None
            continue
        path = root / relative
        if path.is_symlink():
            mode, data = "120000", os.fsencode(os.readlink(path))
        elif path.is_file():
            mode = "100755" if path.stat().st_mode & stat.S_IXUSR else "100644"
            data = path.read_bytes()
        elif not path.exists():
            entries[relative] = None
            continue
        else:
            raise RoundEvidenceError(
                f"unsupported output type: {relative}; {next_step()}"
            )
        oid = git(root, "hash-object", "-w", "--stdin", data=data).decode().strip()
        entries[relative] = f"{mode} blob {oid}"
    # A staged edit whose working bytes reverted is not delivered output.
    entries = {
        path: value for path, value in entries.items() if before.get(path) != value
    }
    return {
        "agent": agent,
        **(
            {"native_binding": str(record.resolve())}
            if native_ownership is not None and record is not None
            else {}
        ),
        **({"declared_loss": declared_loss} if declared_loss is not None else {}),
        "owner": owner,
        "terminal_state": state,
        "expected_base": base,
        "observed_head": head,
        "committed": not dirty,
        "produced_entries": entries,
        "workspace": str(root.resolve()),
        "workspace_closeout": "dirty" if dirty else "retained-clean",
        "worktree_list": git(root, "worktree", "list", "--porcelain").decode(),
        "captured_at": datetime.now(UTC).isoformat(),
    }


def resolve_produced_commit(
    root: Path, snapshot: Mapping[str, Any], admitted: str
) -> str:
    base = snapshot["expected_base"]
    before = tree(root, base)
    entries = snapshot["produced_entries"]
    if snapshot["committed"]:
        candidates = [snapshot["observed_head"]]
    elif not entries:
        candidates = [base]
    else:
        git(root, "merge-base", "--is-ancestor", base, admitted)
        candidates = (
            git(root, "rev-list", "--reverse", f"{base}..{admitted}")
            .decode()
            .splitlines()
        )
        # The orchestrator may commit returned output in its linked checkout
        # before cherry-picking it. Retain that producing commit, which need not
        # itself be an ancestor of admission, just like a self-committing writer.
        workspace = Path(snapshot["workspace"])
        if workspace.exists() and not git(workspace, "status", "--porcelain=v1", "-z"):
            candidates.insert(0, git(workspace, "rev-parse", "HEAD").decode().strip())
    for commit in candidates:
        after = tree(root, commit)
        changed = {
            p: after.get(p)
            for p in before.keys() | after.keys()
            if before.get(p) != after.get(p)
        }
        if changed == entries:
            return str(commit)
    raise RoundEvidenceError(
        f"writer {snapshot['owner']!r} has no commit matching its captured output; {next_step(ROUTE_COLLECT)}"
    )


def native_producing_interval(
    root: Path,
    snapshot: Mapping[str, Any],
    admitted: str,
    expected_cards: Sequence[str] | None = None,
) -> tuple[str, str]:
    """Find one verbatim shared-writer commit; preserve the launch base separately.

    Native writers share a checkout and finish before the orchestrator commits
    each disjoint output in sequence. Each canonical receipt still proves an
    exact whole commit difference, with no change to the provenance validator.
    """
    from tools import codex_native

    binding_path = Path(snapshot["native_binding"])
    binding = json.loads(binding_path.read_text())
    codex_native.binding_records(binding)
    declaration = json.loads(Path(binding["declaration"]).read_text())
    call = next(
        a["native_call"]
        for a in declaration["agents"]
        if a["agent"] == binding["agent"]
    )
    launch_base = call["writer_dispatch"]["base"]
    if (
        expected_cards is not None
        and list(expected_cards) != call["writer_dispatch"]["test_scope"]["cards"]
    ):
        raise RoundEvidenceError(
            f"native collection cards differ from declared writer scope; {next_step(ROUTE_COLLECT_CARDS)}"
        )
    if (
        snapshot["expected_base"] != launch_base
        or snapshot["agent"] != binding["agent"]
    ):
        raise RoundEvidenceError(
            f"native capture differs from its declared agent/base; {next_step(ROUTE_CAPTURE)}"
        )
    git(root, "merge-base", "--is-ancestor", launch_base, admitted)
    entries = snapshot["produced_entries"]
    if not entries:
        return launch_base, launch_base
    for commit in (
        git(
            root,
            "rev-list",
            "--reverse",
            "--first-parent",
            f"{launch_base}..{admitted}",
        )
        .decode()
        .splitlines()
    ):
        parents = git(root, "rev-list", "--parents", "-n", "1", commit).decode().split()
        if len(parents) != 2:
            continue
        base = parents[1]
        before, after = tree(root, base), tree(root, commit)
        changed = {
            p: after.get(p)
            for p in before.keys() | after.keys()
            if before.get(p) != after.get(p)
        }
        if changed == entries:
            return base, commit
    raise RoundEvidenceError(
        f"native writer needs its own byte-verbatim producing commit; {next_step(ROUTE_COLLECT)}"
    )


def generate_round(
    root: Path,
    guide: str,
    wave: int,
    snapshots: Sequence[Mapping[str, Any]],
    admitted_head: str,
    cards: Sequence[str] | None = None,
    closed: Mapping[str, str] | None = None,
    declared: Sequence[str] = (),
    integration_repairs: Mapping[str, str] | None = None,
    integration_only: bool = False,
) -> dict[str, Any]:
    ownership = {} if integration_only else plan_ownership(guide, wave)
    integration_wave = not integration_only and not ownership
    if integration_wave and (
        cards is not None or any(snapshot.get("agent") for snapshot in snapshots)
    ):
        raise RoundEvidenceError(
            f"integration wave {wave} does not admit named writer captures or --cards; {next_step(ROUTE_COLLECT_INTEGRATION_ONLY)}"
        )
    integration_ownership = (
        _all_plan_ownership(guide) if integration_wave else ownership
    )
    integration_repair = parse_integration_repairs(integration_repairs or {})
    declared_paths = [str(path) for path in declared]
    agents = (
        {}
        if integration_only
        else {
            agent.name: agent
            for agent in wave_card_subset(
                [agent for agent in tier.read_plan(guide) if agent.wave == wave],
                cards,
                wave,
                closed,
            )
        }
    )
    if integration_only and any(snapshot.get("agent") for snapshot in snapshots):
        raise RoundEvidenceError(
            f"integration-only collection cannot include card writers; {next_step(ROUTE_COLLECT)}"
        )
    closed_norm = {
        tier.normalise_card(card): tier.normalise_card(sibling)
        for card, sibling in (closed or {}).items()
    }
    closes_via: dict[str, list[str]] = {}
    for closed_card, sibling in closed_norm.items():
        closes_via.setdefault(sibling, []).append(closed_card)
    named = [snapshot.get("agent") for snapshot in snapshots if snapshot.get("agent")]
    if set(named) != set(agents):
        raise RoundEvidenceError(
            f"captures do not cover the card subset exactly once; {next_step(ROUTE_COLLECT_CARDS)}"
            if cards is not None
            else f"captures do not cover every wave agent exactly once; retry with --cards <card ids> to collect only the affected agents; {next_step(ROUTE_COLLECT_CARDS)}"
        )
    conflicted = sorted(
        {
            str(snapshot["agent"])
            for snapshot in snapshots
            if "declared_loss" in snapshot and named.count(snapshot["agent"]) > 1
        }
    )
    if conflicted:
        raise RoundEvidenceError(
            "DECLARED_LOSS_CONFLICT: a declared-loss capture and another capture "
            f"name the same agent: {', '.join(conflicted)}; collect only one of them; {next_step(ROUTE_COLLECT)}"
        )
    owners = [snapshot["owner"] for snapshot in snapshots]
    if len(owners) != len(set(owners)):
        raise RoundEvidenceError(
            f"duplicate terminal writer; {next_step(ROUTE_COLLECT)}"
        )
    manifests, records, receipts = [], [], []
    unadmitted_blocks: list[Mapping[str, Any]] = []
    adoptions: list[dict[str, str]] = []
    for snapshot in snapshots:
        owner, name = snapshot["owner"], snapshot.get("agent")
        entries = snapshot["produced_entries"]
        paths = sorted(entries)
        cards = list(agents[name].cards) if name else []
        unadmitted = snapshot.get("unadmitted_writer")
        if unadmitted is not None:
            expected_cards = sorted(tier.normalise_card(card) for card in cards)
            actual_cards = sorted(
                tier.normalise_card(card)
                for card in unadmitted.get("cards", [])
                if isinstance(card, str)
            )
            if actual_cards != expected_cards:
                raise RoundEvidenceError(
                    f"UNADMITTED_WRITER_CARDS: capture block Cards differ from the agent's collected scope; {next_step(ROUTE_COLLECT)}"
                )
            unadmitted_blocks.append(unadmitted)
        if name:
            cards = cards + [
                closed_card
                for own_card in cards
                for closed_card in closes_via.get(tier.normalise_card(own_card), ())
            ]
        elif not snapshot["committed"]:
            raise RoundEvidenceError(
                f"integration writer has uncommitted output; {next_step(ROUTE_CAPTURE_INTEGRATION)}"
            )
        # Ownership is measured for every writer, named or not. While this check
        # sat inside the named branch, the integration writer carried any path at
        # all into the admitted diff: identical bytes refused under an agent's
        # name and passed under `orchestrator:integration`.
        if name:
            boundaries = ownership[name]
        else:
            # This branch belongs only to the integration owner.  A declaration
            # widens it only when the round also records a nonempty repair reason;
            # it never widens a named writer, whose declared path is adopted below.
            unrecorded = [
                path
                for path in outside_ownership(
                    integration_boundary(integration_ownership), paths
                )
                if path not in declared_paths or path not in integration_repair
            ]
            if unrecorded:
                raise OwnershipRefusal(
                    f"writer {owner!r} changed outside guide ownership: {unrecorded}; {next_step(ROUTE_COLLECT_INTEGRATION)}",
                    ownership_diagnosis(guide, wave, owner, name, unrecorded),
                )
            boundaries = integration_boundary(integration_ownership, declared)
        outside = outside_ownership(boundaries, paths)
        if name:
            # A named writer's boundary is never widened, by a declaration or by
            # an owner label. The integration owner may instead adopt a path the
            # writer produced outside its agent line, only one it declared with a
            # nonempty repair reason: the power it already has to commit those
            # bytes itself, with the writer's provenance kept in the collection.
            adopted = [
                path
                for path in outside
                if path in declared_paths and path in integration_repair
            ]
            adoptions.extend(
                {
                    "writer": owner,
                    "agent": name,
                    "path": path,
                    "reason": integration_repair[path],
                }
                for path in adopted
            )
            outside = [path for path in outside if path not in adopted]
        if outside:
            raise OwnershipRefusal(
                f"writer {owner!r} changed outside guide ownership: {outside}; {next_step(ROUTE_COLLECT_INTEGRATION)}",
                ownership_diagnosis(guide, wave, owner, name, outside),
            )
        if "native_binding" in snapshot:
            if name is None:
                raise RoundEvidenceError(
                    f"native capture requires a declared agent; {next_step(ROUTE_DECLARE)}"
                )
            produced_base, final = native_producing_interval(
                root, snapshot, admitted_head, agents[name].cards
            )
        else:
            produced_base, final = (
                snapshot["expected_base"],
                resolve_produced_commit(root, snapshot, admitted_head),
            )
        workspace = Path(snapshot["workspace"])
        closeout = snapshot.get("workspace_closeout")
        # A dirty capture predates the orchestrator's verbatim commit. It needs
        # a live clean closeout; a removed path can never satisfy it vacuously.
        if (
            closeout not in {"retained-clean", "dirty"}
            or not snapshot.get("worktree_list")
            or (closeout == "dirty" and not workspace.exists())
            or (
                workspace.exists()
                and git(
                    workspace, "status", "--porcelain=v1", "-z", "--untracked-files=all"
                )
            )
        ):
            raise RoundEvidenceError(
                f"writer {owner!r} workspace closeout is not clean"
                " — make the producing commit in the writer's workspace from the "
                f"captured bytes, then re-capture; {next_step(ROUTE_CAPTURE)}"
            )
        state = snapshot["terminal_state"]
        record = {
            "owner": owner,
            "final_head": final,
            "actual_changed_paths": paths,
            "terminal_state": state,
            "workspace_closeout": "clean",
            "collector_status": "bounded-shutdown"
            if state == "blocked"
            else "normal"
            if paths
            else "no-op",
        }
        if _instant(snapshot.get("captured_at")) is None:
            raise RoundEvidenceError(
                f"writer {owner!r} capture time is not RFC 3339; {next_step(ROUTE_CAPTURE)}"
            )
        manifest = {"owner": owner, "cards": cards, "owned_paths": paths}
        if snapshot.get("agent") is None:
            manifest["role"] = "integration"
        else:
            manifest["agent"] = name
        receipt = collect_receipts(
            [manifest], produced_base, "isolated", [record], paths, root=root
        )[0]
        manifests.append(manifest)
        records.append({**record, "expected_base": produced_base})
        receipts.append(receipt)
    declared_set, repair_set = set(declared_paths), set(integration_repair)
    if declared_set != repair_set:
        missing = sorted(declared_set - repair_set)
        stray = sorted(repair_set - declared_set)
        details = []
        if missing:
            details.append(f"paths without reasons: {missing}")
        if stray:
            details.append(f"reasons without --integration-path: {stray}")
        raise RoundEvidenceError(
            "integration declaration and repair paths differ: "
            + "; ".join(details)
            + "; "
            + next_step(ROUTE_COLLECT_INTEGRATION)
        )
    # The existing consumer, not this generator, decides whether the union and the delivered bytes
    # are complete; integration paths receive no exemption. Each receipt already passed one-owner
    # normalization. Across repeated dispatches, overlapping paths are legal only for a proven
    # delivery chain; distinct planned agents still cannot claim one output. The two-owner
    # writer/integrator allowance is unchanged.
    adopted_claims = {(row["writer"], row["path"]) for row in adoptions}
    claims: dict[str, list[int]] = {}
    for index, manifest in enumerate(manifests):
        for path in manifest["owned_paths"]:
            if (manifest["owner"], path) not in adopted_claims:
                claims.setdefault(path, []).append(index)
    for path, claimants in claims.items():
        if len(claimants) < 2 or (
            len(claimants) == 2
            and sum(manifests[i].get("role") == "integration" for i in claimants) == 1
        ):
            continue
        for offset, left in enumerate(claimants):
            for right in claimants[offset + 1 :]:
                left_agent, right_agent = (
                    snapshots[left].get("agent"),
                    snapshots[right].get("agent"),
                )
                if (left_agent and right_agent and left_agent != right_agent) or not (
                    _writer_precedes(root, receipts[left], receipts[right])
                    or _writer_precedes(root, receipts[right], receipts[left])
                ):
                    raise RoundEvidenceError(
                        f"ownership overlap: {path!r} is claimed by more than one worker: "
                        + ", ".join(sorted(manifests[i]["owner"] for i in claimants))
                        + "; "
                        + next_step(ROUTE_COLLECT_CARDS)
                    )
    validate_writer_provenance(
        root, receipts, admitted_head=admitted_head, manifest={"workers": manifests}
    )
    result = {
        "manifest": {"workers": manifests},
        "terminal_records": records,
        "receipts": receipts,
        "writers": sorted(
            (
                {
                    "owner": receipt["owner"],
                    "final_head": receipt["final_head"],
                    "workspace_closeout": receipt["workspace_closeout"],
                    "joined_at": snapshot["captured_at"],
                    "terminal_receipt": receipt,
                }
                for snapshot, receipt in zip(snapshots, receipts, strict=True)
            ),
            key=lambda row: row["owner"],
        ),
    }
    if agents:
        collection_card_coverage(
            result,
            [card for agent in agents.values() for card in agent.cards],
            root=root,
        )
    if closed_norm:
        result["closed"] = closed_norm
    # OP-05 (round-17 package): the declaration came from argv and survived nowhere, so a retained
    # collection could not say what widened its own admission. It is recorded as passed, whether
    # or not a writer produced those paths, because an unused declaration is the one a reviewer
    # most needs to see. The key stays conditional: `tests/test_round_evidence.py` asserts the
    # exact four-key result of a `collect` run carrying no declaration.
    if adoptions:
        result["integration_adoption"] = adoptions
    if unadmitted_blocks:
        result["unadmitted_writer"] = unadmitted_blocks
    if declared_paths:
        result["integration_declaration"] = sorted(set(declared_paths))
        result["integration_repair"] = [
            {"path": path, "reason": integration_repair[path]}
            for path in sorted(integration_repair)
        ]
    return result


def admission_cards(guide: str, cards: Sequence[str] | None = None) -> list[str]:
    """Resolve a verifier's explicit scope from its guide and admitted subset."""
    planned = required_card_ids(
        [card for agent in tier.read_plan(guide) for card in agent.cards]
    )
    selected = planned if cards is None else required_card_ids(cards)
    outside = selected - planned
    if outside:
        raise RoundEvidenceError(
            "required cards are outside the guide plan: "
            + ", ".join(sorted(outside))
            + "; "
            + next_step(ROUTE_ADMITTED_STATE_CARDS)
        )
    if any(field in guide for field in WRITERLESS_FILES):
        selected &= writer_cards(guide)
    return sorted(selected)


def required_card_ids(cards: Sequence[str]) -> set[str]:
    """Read card IDs from an explicit execution scope, never from its receipts."""
    result = set()
    guides = set()
    for card in cards:
        identifier = card.rsplit("#", 1)[-1] if isinstance(card, str) else ""
        if not re.fullmatch(r"IMPL-\d+", identifier):
            raise RoundEvidenceError(
                f"invalid required card: {card!r}; {next_step(ROUTE_ADMITTED_STATE_CARDS)}"
            )
        if "#" in card:
            guides.add(card.rsplit("#", 1)[0])
        result.add(tier.normalise_card(identifier))
    if len(guides) > 1:
        raise RoundEvidenceError(
            f"card coverage cannot combine different guide identities; {next_step(ROUTE_ADMITTED_STATE_CARDS)}"
        )
    if not result:
        raise RoundEvidenceError(
            f"card coverage needs a nonempty execution scope; {next_step(ROUTE_ADMITTED_STATE_CARDS)}"
        )
    return result


@lru_cache(maxsize=4096)
def _commit_delta(
    root_path: str, before: str, after: str
) -> tuple[tuple[str, tuple[str | None, str | None]], ...]:
    if not FULL_SHA.fullmatch(before) or not FULL_SHA.fullmatch(after):
        raise RoundEvidenceError(f"commit must be a full lowercase SHA; {next_step()}")
    changes: dict[str, tuple[str | None, str | None]] = {}
    records = git(
        Path(root_path), "diff-tree", "-r", "-z", "--no-renames", before, after
    ).split(b"\0")
    for offset in range(0, len(records) - 1, 2):
        metadata, raw_path = records[offset : offset + 2]
        if not metadata:
            continue
        old_mode, new_mode, old_oid, new_oid, _status = metadata.decode("ascii").split()

        def value(mode: str, oid: str) -> str | None:
            if oid == "0" * len(oid):
                return None
            kind = "commit" if mode == "160000" else "blob"
            return f"{mode} {kind} {oid}"

        changes[raw_path.decode()] = (
            value(old_mode[1:] if old_mode.startswith(":") else old_mode, old_oid),
            value(new_mode, new_oid),
        )
    return tuple(sorted(changes.items()))


def _writer_precedes(
    root: Path, earlier: Mapping[str, Any], later: Mapping[str, Any]
) -> bool:
    """Prove ancestry or one intervening commit with the earlier writer's exact mode and blob entries."""

    def ancestor(before: str, after: str) -> bool:
        result = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", before, after],
            capture_output=True,
            check=False,
        )
        if result.returncode not in {0, 1}:
            raise RoundEvidenceError(
                f"cannot establish sequential writer ancestry; {next_step()}"
            )
        return result.returncode == 0

    base, head, next_base = (
        earlier["expected_base"],
        earlier["final_head"],
        later["expected_base"],
    )
    root_path = str(root.resolve())
    if base == next_base or not ancestor(base, next_base):
        return False
    if ancestor(head, next_base):
        return True
    produced = {path for path, _ in _commit_delta(root_path, base, head)}
    if not produced:
        return False
    landing_commits = (
        git(root, "rev-list", "--ancestry-path", f"{base}..{next_base}")
        .decode()
        .splitlines()
    )
    return any(
        produced.isdisjoint(path for path, _ in _commit_delta(root_path, head, commit))
        for commit in landing_commits
    )


_COLLECTION_COVERAGE_SUCCESS_MAXSIZE = 256
MISSING_CARD_RECEIPT_ROUTES = (
    "; capture each writer with round_evidence.py capture, declare a host-killed "
    "writer with capture --lost, or repair the card; only as a last resort, after "
    "a committed operator decision row naming the cards and commits, recover "
    "committed bytes with capture --unadmitted <decision path#row>"
)
_collection_coverage_successes: OrderedDict[
    tuple[str, str, str, tuple[str, ...]], None
] = OrderedDict()


def collection_card_coverage(
    collected: Mapping[str, Any],
    required_cards: Sequence[str],
    *,
    root: Path | None = None,
) -> None:
    """Bind required cards from the execution scope to collected non-integration writers."""
    required = required_card_ids(required_cards)
    cache_key = None
    try:
        manifest_digest = hashlib.sha256(
            canonical_json(collected.get("manifest", {})).encode()
        ).hexdigest()
        receipt_rows = collected.get("receipts")
        receipts_digest = hashlib.sha256(
            canonical_json(receipt_rows).encode()
        ).hexdigest()
        cache_key = (
            str(root.resolve()) if root is not None else "",
            receipts_digest,
            manifest_digest,
            tuple(sorted(required)),
        )
    except (TypeError, ValueError):
        pass
    if cache_key is not None and cache_key in _collection_coverage_successes:
        _collection_coverage_successes.move_to_end(cache_key)
        return
    manifest = collected.get("manifest", {})
    entries = manifest.get("workers") if isinstance(manifest, Mapping) else None
    if not isinstance(entries, list) or not entries:
        raise RoundEvidenceError(
            f"card coverage needs the collected ownership manifest; {next_step(ROUTE_COLLECT)}"
        )
    attribution: dict[str, dict[str, list[str]]] = {}
    integration: set[str] = set()
    for entry in entries:
        normalized, errors = normalize_ownership([entry])
        if errors:
            raise RoundEvidenceError(
                "card attribution: "
                + "; ".join(errors)
                + "; "
                + next_step(ROUTE_COLLECT)
            )
        owner = next(iter(normalized))
        if owner in attribution:
            raise RoundEvidenceError(
                f"duplicate card manifest owner: {owner!r}; {next_step(ROUTE_COLLECT)}"
            )
        attribution[owner] = normalized[owner]
        if entry.get("role") == "integration":
            integration.add(owner)
            if normalized[owner]["cards"]:
                raise RoundEvidenceError(
                    f"integration writer {owner!r} cannot supply card receipts; {next_step(ROUTE_CAPTURE)}"
                )
    receipts = collected["receipts"]
    if {row["owner"] for row in receipts} != set(attribution):
        raise RoundEvidenceError(
            f"card manifest owners differ from terminal receipts; {next_step(ROUTE_COLLECT)}"
        )
    covered: dict[str, list[Mapping[str, Any]]] = {}
    for receipt in receipts:
        owner = receipt["owner"]
        own = attribution[owner]
        if sorted(receipt["cards"]) != sorted(own["cards"]) or sorted(
            receipt["actual_changed_paths"]
        ) != sorted(own["owned_paths"]):
            raise RoundEvidenceError(
                f"writer {owner!r} card/path attribution differs from collected manifest; {next_step(ROUTE_COLLECT)}"
            )
        if owner in integration:
            continue
        for card in required_card_ids(own["cards"]):
            previous = covered.setdefault(card, [])
            if any(
                root is None
                or not (
                    _writer_precedes(root, before, receipt)
                    or _writer_precedes(root, receipt, before)
                )
                for before in previous
            ):
                raise RoundEvidenceError(
                    f"card {card} is attributed to more than one writer: "
                    f"{[row['owner'] for row in previous]!r}, {owner!r}; "
                    f"sequential delivery before the next writer base is unproven; {next_step(ROUTE_COLLECT)}"
                )
            previous.append(receipt)
    missing = required - covered.keys()
    if missing:
        raise RoundEvidenceError(
            "missing card receipts: "
            + ", ".join(sorted(missing))
            + MISSING_CARD_RECEIPT_ROUTES
            + "; "
            + next_step(ROUTE_CAPTURE)
        )
    if cache_key is not None:
        _collection_coverage_successes[cache_key] = None
        _collection_coverage_successes.move_to_end(cache_key)
        if len(_collection_coverage_successes) > _COLLECTION_COVERAGE_SUCCESS_MAXSIZE:
            _collection_coverage_successes.popitem(last=False)


def clear_derivation_cache() -> None:
    _collection_coverage_successes.clear()
    clear_writer_provenance_cache()
    _commit_delta.cache_clear()


def collection_reaches(
    root: Path,
    collected: Mapping[str, Any],
    head: str,
    *,
    required_cards: Sequence[str] | None = None,
) -> list[Any]:
    """Require matching receipts, clean closeouts and a writer union producing the requested head."""
    writers = collected["writers"]
    if [row["terminal_receipt"] for row in writers] != sorted(
        collected["receipts"], key=lambda row: row["owner"]
    ):
        raise RoundEvidenceError(
            f"collected writer projection differs from terminal receipts; {next_step(ROUTE_COLLECT)}"
        )
    validate_writer_provenance(
        root,
        collected["receipts"],
        admitted_head=head,
        manifest=collected.get("manifest"),
        required_cards=required_cards,
    )
    if required_cards is not None:
        collection_card_coverage(collected, required_cards, root=root)
    return list(writers)


def merge_collections(
    collected: Mapping[str, Any] | Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Merge disjoint per-wave collections before checking joint freshness against HEAD."""
    collections = [collected] if isinstance(collected, Mapping) else list(collected)
    if not collections:
        raise RoundEvidenceError(
            f"admission needs at least one collection; {next_step(ROUTE_ADMITTED_PROBE)}"
        )
    writers: list[Any] = []
    receipts: list[Any] = []
    manifests: list[Any] = []
    complete_manifests = True
    seen: set[str] = set()
    for one in collections:
        for writer in one["writers"]:
            owner = writer["owner"]
            if owner in seen:
                raise RoundEvidenceError(
                    f"writer {owner!r} is admitted by more than one collection; {next_step(ROUTE_ADMITTED_PROBE)}"
                )
            seen.add(owner)
            writers.append(writer)
        receipts.extend(one["receipts"])
        manifest = one.get("manifest", {})
        entries = manifest.get("workers") if isinstance(manifest, Mapping) else None
        if isinstance(entries, list):
            manifests.extend(entries)
        else:
            complete_manifests = False
    result: dict[str, Any] = {
        "writers": sorted(writers, key=lambda row: row["owner"]),
        "receipts": receipts,
    }
    if complete_manifests:
        result["manifest"] = {"workers": manifests}
    return result


def admitted_probe(
    root: Path,
    collected: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    head: str,
    *,
    required_cards: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Check collection freshness before launch without inventing a verifier record or admitting a launch."""
    checkout = git(root, "rev-parse", "HEAD").decode().strip()
    if head != checkout:
        raise RoundEvidenceError(
            f"admitted head {head} is not the checkout's HEAD {checkout}; {next_step(ROUTE_ADMITTED_PROBE)}"
        )
    return {
        "admission_kind": "probe",
        "canonical_cwd": str(root.resolve()),
        "expected_base": head,
        "execution_owner": "probe",
        "verdict_owner": "probe",
        "writers": collection_reaches(
            root, merge_collections(collected), head, required_cards=required_cards
        ),
    }


ROUND_GAP_DRIVER = f"python3 {shlex.quote(str(Path(__file__).resolve().parents[1] / 'tools' / 'wave_driver.py'))}"
ROUND_GAP_VERIFY_ROUTE = (
    f"{ROUND_GAP_DRIVER} launch-verify --guide <guide> --report <implementation report> "
    "--head <full head SHA> --wave <wave> --required-readings <readings> "
    "--model <family alias> --effort <effort> --run-nonce <nonce> --out <directory>"
)
ROUND_GAP_OUTCOME_ROUTE = (
    f"{ROUND_GAP_DRIVER} launch-outcome --source <source report> --verification "
    "<verification report> --guide <guide> --head <full head SHA> --model "
    "<family alias> --effort <effort> --run-nonce <nonce> --target <target> "
    "--out <directory>"
)
ROUND_GAP_COMMIT_ROUTE = (
    f"python3 {shlex.quote(str(Path(__file__).resolve().parents[1] / 'tools' / 'lifecycle_gate_dispatch.py'))} "
    f"{ARTIFACT_COMMIT_ARGUMENTS}"
)
ROUND_GAP_COMMIT_WORD = re.compile(r"\b[0-9a-f]{7,40}\b")


def _gap_driver(*words: object) -> str:
    return " ".join([ROUND_GAP_DRIVER, *(str(word) for word in words)])


def _gap_is_ancestor(root: Path, commit: str, head: str) -> bool:
    from tools.round_close import RoundCloseError, _is_ancestor

    try:
        return _is_ancestor(root, commit, head)
    except RoundCloseError as error:
        detail, route = untail(error)
        raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error


def _gap_integration_receipt_heads(
    root: Path, collections: Sequence[Path], *, error_prefix: str
) -> list[str]:
    heads: list[str] = []
    for path in collections:
        try:
            collection = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RoundEvidenceError(
                f"{error_prefix}: --collection {path}: {error}; "
                + next_step(
                    f"{ROUND_GAP_VERIFY_ROUTE} --collection <a collect.json close-round wrote>"
                )
            ) from error
        manifest = (
            collection.get("manifest") if isinstance(collection, Mapping) else None
        )
        workers = manifest.get("workers") if isinstance(manifest, Mapping) else None
        integration = [
            worker
            for worker in workers or ()
            if isinstance(worker, Mapping) and worker.get("role") == "integration"
        ]
        if not integration:
            continue
        receipts = collection.get("receipts")
        for worker in integration:
            owner = worker.get("owner")
            receipt = next(
                (
                    row
                    for row in receipts or ()
                    if isinstance(row, Mapping) and row.get("owner") == owner
                ),
                None,
            )
            head = receipt.get("final_head") if receipt is not None else None
            if not isinstance(head, str) or FULL_SHA.fullmatch(head) is None:
                raise RoundEvidenceError(
                    f"{error_prefix}: --collection {path} has no integration receipt for {owner}; "
                    + next_step()
                )
            heads.append(head)
    unique = list(dict.fromkeys(heads))
    if not unique:
        return []
    latest = [
        candidate
        for candidate in unique
        if all(_gap_is_ancestor(root, other, candidate) for other in unique)
    ]
    if len(latest) != 1:
        raise RoundEvidenceError(
            f"{error_prefix}: --collection integration receipts do not form one ancestry chain; "
            + next_step()
        )
    return latest


def _gap_collection_reached_head(
    root: Path, collections: Sequence[Path], *, error_prefix: str
) -> str | None:
    integration_heads = _gap_integration_receipt_heads(
        root, collections, error_prefix=error_prefix
    )
    if not integration_heads:
        return None
    reached = integration_heads[0]
    for path in collections:
        try:
            collection = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise RoundEvidenceError(
                f"{error_prefix}: --collection {path}: {error}; "
                + next_step(
                    f"{ROUND_GAP_VERIFY_ROUTE} --collection <a collect.json close-round wrote>"
                )
            ) from error
        manifest = (
            collection.get("manifest") if isinstance(collection, Mapping) else None
        )
        workers = manifest.get("workers") if isinstance(manifest, Mapping) else None
        if not isinstance(workers, list) or any(
            isinstance(worker, Mapping) and worker.get("role") == "integration"
            for worker in workers
        ):
            continue
        owners = {
            worker.get("owner")
            for worker in workers
            if isinstance(worker, Mapping)
            and worker.get("role") == "writer"
            and isinstance(worker.get("owner"), str)
        }
        if not owners:
            continue
        receipts = collection.get("receipts")
        by_owner = {
            receipt.get("owner"): receipt
            for receipt in receipts or ()
            if isinstance(receipt, Mapping) and isinstance(receipt.get("owner"), str)
        }
        if owners - by_owner.keys():
            raise RoundEvidenceError(
                f"{error_prefix}: --collection {path} is missing writer receipts; "
                + next_step()
            )
        writer_receipts = [
            by_owner[owner] for owner in sorted(o for o in owners if isinstance(o, str))
        ]
        for receipt in writer_receipts:
            writer_head = receipt.get("final_head")
            if (
                not isinstance(writer_head, str)
                or FULL_SHA.fullmatch(writer_head) is None
            ):
                raise RoundEvidenceError(
                    f"{error_prefix}: --collection {path} has an invalid writer head; "
                    + next_step()
                )
            if writer_head != reached and not _gap_is_ancestor(
                root, reached, writer_head
            ):
                raise RoundEvidenceError(
                    f"{error_prefix}: --collection writer head {writer_head} does not descend from {reached}; "
                    + next_step(
                        _gap_driver(
                            "prepare", "<guide>", "<the wave of that writer>", reached
                        )
                    )
                )

        def precedes(earlier: Mapping[str, Any], later: Mapping[str, Any]) -> bool:
            if earlier.get("final_head") == later.get("final_head"):
                return True
            if _gap_is_ancestor(
                root, str(earlier["final_head"]), str(later["final_head"])
            ):
                return True
            try:
                return _writer_precedes(root, earlier, later)
            except (KeyError, TypeError, ValueError, RoundEvidenceError):
                return False

        latest = [
            candidate
            for candidate in writer_receipts
            if all(
                other is candidate or precedes(other, candidate)
                for other in writer_receipts
            )
        ]
        if len(latest) != 1:
            raise RoundEvidenceError(
                f"{error_prefix}: --collection writer receipts do not form one sequential reach from {reached}; "
                + next_step()
            )
        reached = str(latest[0]["final_head"])
    return reached


def _gap_collection_bases(path: Path, *, error_prefix: str) -> tuple[str, ...]:
    try:
        collection = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RoundEvidenceError(
            f"{error_prefix}: --collection {path}: {error}; "
            + next_step(
                f"{ROUND_GAP_VERIFY_ROUTE} --collection <a collect.json close-round wrote>"
            )
        ) from error
    records = (
        collection.get("terminal_records") if isinstance(collection, Mapping) else None
    )
    bases = {
        row.get("expected_base")
        for row in records or ()
        if isinstance(row, Mapping) and isinstance(row.get("expected_base"), str)
    }
    if not bases:
        receipts = (
            collection.get("receipts") if isinstance(collection, Mapping) else None
        )
        bases = {
            row.get("expected_base")
            for row in receipts or ()
            if isinstance(row, Mapping) and isinstance(row.get("expected_base"), str)
        }
    named = tuple(sorted(str(value) for value in bases))
    if any(FULL_SHA.fullmatch(base) is None for base in named):
        raise RoundEvidenceError(
            f"{error_prefix}: --collection {path} has an invalid writer base; "
            + next_step()
        )
    return named


def _gap_ordered_collection_bases(
    root: Path, path: Path, bases: Sequence[str], *, error_prefix: str
) -> tuple[str, ...]:
    if not bases:
        return ()
    ordered = tuple(
        sorted(
            bases, key=lambda base: (int(git(root, "rev-list", "--count", base)), base)
        )
    )
    if any(
        not _gap_is_ancestor(root, earlier, later)
        for earlier, later in zip(ordered, ordered[1:], strict=False)
    ):
        raise RoundEvidenceError(
            f"{error_prefix}: --collection {path} has multiple writer bases; "
            + next_step()
        )
    return ordered


def _gap_receipt_covered_start(root: Path, path: Path, start: str, end: str) -> str:
    """Advance across receipt-covered spans before asking the gap rule to judge the range."""

    try:
        collection = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return start
    receipts = collection.get("receipts") if isinstance(collection, Mapping) else None
    spans = [
        (str(row["expected_base"]), str(row["final_head"]))
        for row in receipts or ()
        if isinstance(row, Mapping)
        and isinstance(row.get("expected_base"), str)
        and isinstance(row.get("final_head"), str)
        and FULL_SHA.fullmatch(row["expected_base"]) is not None
        and FULL_SHA.fullmatch(row["final_head"]) is not None
    ]
    advanced = True
    while advanced and start != end:
        advanced = False
        for base, receipt_head in spans:
            if (
                receipt_head != start
                and _gap_is_ancestor(root, base, start)
                and _gap_is_ancestor(root, start, receipt_head)
                and _gap_is_ancestor(root, receipt_head, end)
            ):
                start, advanced = receipt_head, True
    return start


def _gap_collection_expected_base(
    root: Path, path: Path, *, error_prefix: str
) -> str | None:
    bases = _gap_ordered_collection_bases(
        root,
        path,
        _gap_collection_bases(path, error_prefix=error_prefix),
        error_prefix=error_prefix,
    )
    return bases[0] if bases else None


def _gap_lifecycle_overlap(root: Path, path: Path, base: str, reached: str) -> bool:
    try:
        collection = json.loads(path.read_text(encoding="utf-8"))
        workers = collection["manifest"]["workers"]
        integration = {w["owner"] for w in workers if w.get("role") == "integration"}
        writers = [r for r in collection["receipts"] if r["owner"] not in integration]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
    return (
        bool(writers)
        and all(
            row.get("collector_status") == "no-op" and row.get("final_head") == base
            for row in writers
        )
        and worker_terminal_record.lifecycle_apart(root, base, reached)
    )


def _gap_declared_gate_commits(
    root: Path, artifacts: Sequence[Any], commits: Sequence[str]
) -> set[str]:
    from tools import global_gate_resumption as resumption
    from tools import round_close

    admitted: set[str] = set()
    for artifact in artifacts if commits else ():
        if not artifact.active or not artifact.verifications:
            continue
        try:
            text = read_artifact(
                root, physical_path(root, artifact.path), encoding="utf-8"
            )
            ref = resumption.reference(text) if resumption.LABEL in text else None
            commit = (
                resumption.read(root, ref).get("declared_gate_commit") if ref else None
            )
            if not isinstance(commit, str) or commit not in commits:
                continue
            verified_at = round_close._adding_commit(root, "HEAD", artifact.path)
        except (OSError, ValueError):
            continue
        if verified_at != commit and _gap_is_ancestor(root, commit, verified_at):
            admitted.add(commit)
    return admitted


def _gap_adopted_commits(
    root: Path,
    commit_paths: Mapping[str, Sequence[str]],
    admitted_acts: Sequence[Path],
    *,
    error_prefix: str,
) -> set[str]:
    rows: list[tuple[str, str, str]] = []
    for path in admitted_acts:
        try:
            collection = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(collection, Mapping):
            continue
        declared = collection.get("integration_declaration")
        repairs = collection.get("integration_repair")
        if not isinstance(declared, list) or not isinstance(repairs, list):
            continue
        base = _gap_collection_expected_base(
            root, Path(path), error_prefix=error_prefix
        )
        if base is None:
            continue
        rows.extend(
            (base, row["path"], row["reason"])
            for row in repairs
            if isinstance(row, Mapping)
            and isinstance(row.get("path"), str)
            and isinstance(row.get("reason"), str)
            and row["path"] in declared
        )
    adopted: set[str] = set()
    for commit, paths in commit_paths.items():
        bound = {
            path
            for base, path, reason in rows
            if path in paths
            and any(
                commit.startswith(word)
                for word in ROUND_GAP_COMMIT_WORD.findall(reason)
            )
            and _gap_is_ancestor(root, commit, base)
        }
        if paths and bound == set(paths):
            adopted.add(commit)
    return adopted


def _gap_commits_admitted(
    root: Path,
    start: str,
    end: str,
    admitted_acts: Sequence[Path],
    *,
    error_prefix: str,
) -> bool:
    from tools import report_preflight, round_close

    commits = git(root, "rev-list", "--first-parent", "--reverse", f"{start}..{end}")
    commit_paths: dict[str, list[str]] = {}
    for commit in commits.decode().splitlines():
        paths = (
            git(
                root, "diff", "--name-only", "--no-renames", "-z", f"{commit}^1", commit
            )
            .decode()
            .split("\0")
        )
        product = [path for path in paths if path and not lifecycle_record(path)]
        if product:
            commit_paths[commit] = product
    non_lifecycle_commits = list(commit_paths)
    if not non_lifecycle_commits:
        return False
    guard = report_preflight._guard()
    artifacts = guard.analyze(root).artifacts
    landed_tokens = {
        token
        for artifact in artifacts
        if artifact.active
        for ref, token in artifact.landed.items()
        if ref in artifact.decisions
    }
    landed_commits = [
        commit
        for commit in non_lifecycle_commits
        if any(commit.startswith(token) for token in landed_tokens)
    ]
    if landed_commits:
        try:
            round_close._require_committed_lifecycle_corpus(
                root, boundary="launch-outcome: a landed gap commit"
            )
        except round_close.RoundCloseError as error:
            detail, route = untail(error, ROUND_GAP_COMMIT_ROUTE)
            raise RoundEvidenceError(
                f"{error_prefix}: {detail}; {next_step(route)}"
            ) from error
        non_lifecycle_commits = [
            commit for commit in non_lifecycle_commits if commit not in landed_commits
        ]
    declared = _gap_declared_gate_commits(root, artifacts, non_lifecycle_commits)
    if declared:
        try:
            round_close._require_committed_lifecycle_corpus(
                root, boundary="launch-outcome: a declared gate commit"
            )
        except round_close.RoundCloseError as error:
            detail, route = untail(error, ROUND_GAP_COMMIT_ROUTE)
            raise RoundEvidenceError(
                f"{error_prefix}: {detail}; {next_step(route)}"
            ) from error
        non_lifecycle_commits = [
            commit for commit in non_lifecycle_commits if commit not in declared
        ]
    adopted = _gap_adopted_commits(
        root,
        {commit: commit_paths[commit] for commit in non_lifecycle_commits},
        admitted_acts,
        error_prefix=error_prefix,
    )
    non_lifecycle_commits = [
        commit for commit in non_lifecycle_commits if commit not in adopted
    ]
    if not non_lifecycle_commits:
        return True
    trailers = guard._inline_repair_trailers(
        git(
            root,
            "log",
            "--no-walk=unsorted",
            "-z",
            guard.INLINE_REPAIR_FORMAT,
            *non_lifecycle_commits,
        ).decode()
    )
    for commit in non_lifecycle_commits:
        refs = trailers.get(commit, set())
        if len(refs) != 1 or (
            guard.inline_repair_refusal(
                root, artifacts, next(iter(refs)), commit=commit
            )
            is not None
        ):
            return False
    return True


def round_gaps(
    root: Path,
    collections: Sequence[Path],
    head: str,
    admitted_acts: Sequence[Path],
    *,
    guide: str,
    wave: int,
    output: Path,
    error_prefix: str,
    attempt_base: str | None = None,
    include_trailing_gap: bool = False,
) -> list[Path]:
    """Order a round's collections and capture every uncovered admitted range once."""

    if not collections:
        return list(collections)

    records: list[tuple[int, Path, tuple[str, ...], str | None]] = []
    for index, path in enumerate(collections):
        bases = _gap_ordered_collection_bases(
            root,
            path,
            _gap_collection_bases(path, error_prefix=error_prefix),
            error_prefix=error_prefix,
        )
        reached = (
            _gap_collection_reached_head(root, (path,), error_prefix=error_prefix)
            if include_trailing_gap
            else None
        )
        if include_trailing_gap:
            if not bases or reached is None:
                raise RoundEvidenceError(
                    f"{error_prefix}: --collection {path} has no readable base or head; "
                    + next_step()
                )
            if not _gap_is_ancestor(root, bases[-1], reached):
                raise RoundEvidenceError(
                    f"{error_prefix}: --collection {path} does not reach its base; "
                    + next_step()
                )
        records.append((index, path, bases, reached))

    if (
        not include_trailing_gap
        and attempt_base is None
        and len(records) == 1
        and len(records[0][2]) <= 1
    ):
        return list(collections)

    output.mkdir(parents=True, exist_ok=True)
    result: list[Path] = []

    def append_gap(
        start: str, end: str, index: int, *, within_collection: bool = False
    ) -> None:
        if start == end:
            return
        changed_paths = [
            path
            for path in git(
                root, "diff", "--name-only", "--no-renames", "-z", start, end
            )
            .decode()
            .split("\0")
            if path
        ]
        changed_paths.sort()
        if not include_trailing_gap and index == 0 and not within_collection:
            changed_paths = [
                path for path in changed_paths if not path.startswith(LIFECYCLE_ROOTS)
            ]
        product = [path for path in changed_paths if not lifecycle_record(path)]
        should_check = include_trailing_gap or index != 0 or within_collection
        if (
            product
            and should_check
            and not _gap_commits_admitted(
                root, start, end, admitted_acts, error_prefix=error_prefix
            )
        ):
            if include_trailing_gap:
                raise RoundEvidenceError(
                    f"{error_prefix}: lifecycle gap contains non-lifecycle paths: "
                    + ", ".join(product)
                    + "; "
                    + next_step(
                        _gap_driver(
                            "close-round",
                            "<wave>",
                            "<run-id>",
                            "--integration-path P --integration-repair 'P=REASON naming the commit'",
                        )
                    )
                )
            range_name = (
                "collection writer bases" if within_collection else "collections"
            )
            raise RoundEvidenceError(
                f"{error_prefix}: commits between {range_name} {start} and {end} "
                "change non-lifecycle paths no admission covers: "
                + ", ".join(product)
                + "; "
                + next_step(
                    f"{ROUND_GAP_VERIFY_ROUTE} --integration-path P "
                    "--integration-repair 'P=REASON naming the commit'"
                )
            )
        if not changed_paths:
            return
        if include_trailing_gap:
            collection_path = output / f"collection-outcome-gap-{index}.json"
            owner = f"orchestrator:outcome-gap-{index}-{end[:12]}"
        elif within_collection:
            collection_path = (
                output / f"collection-within-collection-{len(result)}-{end[:12]}.json"
            )
            owner = f"orchestrator:launch-verify-gap-{len(result)}"
        elif index == 0:
            collection_path = output / "collection-leading-gap.json"
            owner = "orchestrator:launch-verify-leading-gap"
        else:
            collection_path = (
                output / f"collection-between-collections-{len(result)}.json"
            )
            owner = f"orchestrator:launch-verify-gap-{len(result)}"
        try:
            result.append(
                gap_collection(root, guide, wave, start, end, owner, collection_path)
            )
        except RoundEvidenceError as error:
            if not include_trailing_gap:
                raise
            detail, route = untail(error)
            raise RoundEvidenceError(
                f"{error_prefix}: {detail}; {next_step(route)}"
            ) from error

    if include_trailing_gap:

        def outcome_order(
            row: tuple[int, Path, tuple[str, ...], str | None],
        ) -> tuple[int, int, int]:
            reached = row[3]
            assert reached is not None
            return (
                int(git(root, "rev-list", "--count", row[2][0])),
                int(git(root, "rev-list", "--count", reached)),
                row[0],
            )

        records.sort(key=outcome_order)
        first_reached = records[0][3]
        assert first_reached is not None
        reach = first_reached
        starts: list[str | None] = [None]
        previous_reaches: list[str | None] = [None]
        for current in records[1:]:
            current_reached = current[3]
            assert current_reached is not None
            previous_reaches.append(reach)
            overlap = not _gap_is_ancestor(root, reach, current[2][0]) and (
                _gap_lifecycle_overlap(root, current[1], current[2][0], reach)
            )
            starts.append(None if overlap else reach)
            if overlap and _gap_is_ancestor(root, current_reached, reach):
                continue
            if not _gap_is_ancestor(root, reach, current_reached):
                raise RoundEvidenceError(
                    f"{error_prefix}: collections overlap or are not in one ancestry line; "
                    + next_step()
                )
            if not overlap and not _gap_is_ancestor(root, reach, current[2][0]):
                raise RoundEvidenceError(
                    f"{error_prefix}: collection {current[1]} starts before the previous collection reaches {reach}; "
                    + next_step(
                        _gap_driver(
                            "prepare", "<guide>", f"<the wave of {current[1]}>", reach
                        )
                    )
                )
            reach = current_reached
        if not _gap_is_ancestor(root, reach, head):
            raise RoundEvidenceError(
                f"{error_prefix}: last collection head {reach} is not an ancestor of --head {head}; "
                + next_step(
                    f"{ROUND_GAP_OUTCOME_ROUTE} --head <a commit descending from {reach}>"
                )
            )
        trailing_reach: str | None = reach
    else:
        starts = []
        previous_reaches = []
        trailing_reach = None

    next_internal_index = len(records) + 2
    for position, (original_index, path, bases, _reached) in enumerate(records):
        if include_trailing_gap:
            previous = previous_reaches[position]
            start = starts[position]
            if start is not None:
                append_gap(start, bases[0], position)
        else:
            previous = (
                attempt_base
                if original_index == 0
                else _gap_collection_reached_head(
                    root, result, error_prefix=error_prefix
                )
            )
            next_base = bases[0] if bases else None
            overlapping = False
            if previous is not None and next_base is not None and previous != next_base:
                if not _gap_is_ancestor(root, previous, next_base):
                    if original_index and _gap_lifecycle_overlap(
                        root, path, next_base, previous
                    ):
                        overlapping = True
                        reached = _gap_collection_reached_head(
                            root, (path,), error_prefix=error_prefix
                        )
                        if reached is None or _gap_is_ancestor(root, reached, previous):
                            result.append(path)
                            continue
                    if not overlapping:
                        if original_index == 0:
                            raise RoundEvidenceError(
                                f"{error_prefix}: first collection does not descend from "
                                f"attempt base {previous}; "
                                + next_step(
                                    _gap_driver(
                                        "prepare",
                                        "<guide>",
                                        f"<the wave of {path}>",
                                        previous,
                                    )
                                )
                            )
                        raise RoundEvidenceError(
                            f"{error_prefix}: collections have no sequential base "
                            f"between {previous} and {next_base}; "
                            + next_step(
                                _gap_driver(
                                    "prepare",
                                    "<guide>",
                                    f"<the wave of {path}>",
                                    previous,
                                )
                            )
                        )
                elif not overlapping:
                    append_gap(previous, next_base, original_index)

        for base_index, (earlier, later) in enumerate(
            zip(bases, bases[1:], strict=False)
        ):
            start = earlier
            if previous is not None:
                if _gap_is_ancestor(root, later, previous):
                    continue
                if _gap_is_ancestor(root, earlier, previous):
                    start = previous
                elif not _gap_is_ancestor(root, previous, earlier):
                    if include_trailing_gap:
                        raise RoundEvidenceError(
                            f"{error_prefix}: collection {path} writer bases do not align with previous reach {previous}; "
                            + next_step()
                        )
                    raise RoundEvidenceError(
                        f"{error_prefix}: collection {path} has multiple writer bases; "
                        + next_step()
                    )
            start = _gap_receipt_covered_start(root, path, start, later)
            if include_trailing_gap:
                gap_index = next_internal_index
                next_internal_index += 1
            else:
                gap_index = base_index
            append_gap(start, later, gap_index, within_collection=True)
        result.append(path)

    if trailing_reach is not None:
        append_gap(trailing_reach, head, len(records) + 1)

    return result


def gap_collection(
    root: Path, guide: str, wave: int, base: str, head: str, owner: str, output: Path
) -> Path:
    """Capture and collect one integration-only range without replacing evidence."""

    root, output = root.resolve(), output.resolve()
    relative_guide = Path(guide)
    if relative_guide.is_absolute():
        relative_guide = relative_guide.resolve().relative_to(root)
    guide_ref = relative_guide.as_posix()
    stem = output.name.removesuffix(".json")
    artifact_stem = stem.removeprefix("collection-")
    capture_path = output.with_name(f"capture-{artifact_stem}.json")
    checkout = output.with_name(artifact_stem)
    if output.exists() or capture_path.exists() or checkout.exists():
        raise RoundEvidenceError(
            f"refusing to replace existing gap collection artifact at {output}; {next_step(ROUTE_GAP)}"
        )
    if not owner.startswith("orchestrator:"):
        raise RoundEvidenceError(
            f"gap collection owner must be an orchestrator identity; {next_step(ROUTE_GAP)}"
        )
    git(root, "merge-base", "--is-ancestor", base, head)
    changed = (
        git(root, "diff", "--name-only", "--no-renames", "-z", base, head)
        .decode()
        .split("\0")
    )
    paths = sorted(path for path in changed if path)
    cloned = subprocess.run(
        ["git", "clone", "--shared", "--no-checkout", str(root), str(checkout)],
        capture_output=True,
        text=True,
        check=False,
    )
    if cloned.returncode:
        detail = (cloned.stderr or cloned.stdout).strip()
        raise RoundEvidenceError(
            f"gap collection clone failed: {detail}; {next_step()}"
        )
    try:
        checked = subprocess.run(
            ["git", "-C", str(checkout), "checkout", "--detach", head],
            capture_output=True,
            text=True,
            check=False,
        )
        if checked.returncode:
            detail = (checked.stderr or checked.stdout).strip()
            raise RoundEvidenceError(
                f"gap collection checkout failed: {detail}; {next_step()}"
            )
        snapshot = capture(checkout, base, integration_owner=owner)
        capture_path.write_text(canonical_json(snapshot) + "\n", encoding="utf-8")
        # An integration-only collection reads no plan; the terminal names no guide.
        if guide:
            try:
                committed_guide = committed_physical_path(root, head, guide_ref)
                guide_text = blob_at(root, head, committed_guide).decode()
            except GitReadFailed as error:
                raise RoundEvidenceError(
                    f"Git show refused: {error.detail}; {next_step()}"
                ) from error
            except LifecyclePathError as error:
                detail, route = untail(error)
                raise RoundEvidenceError(f"{detail}; {next_step(route)}") from error
        else:
            guide_text = ""
        result = generate_round(
            root,
            guide_text,
            wave,
            [snapshot],
            head,
            declared=paths,
            integration_repairs=dict.fromkeys(
                paths, "captured by the integration gap collection"
            ),
            integration_only=True,
        )
        output.write_text(canonical_json(result) + "\n", encoding="utf-8")
        return output
    except BaseException:  # a refused range leaves nothing a rerun would trip on
        capture_path.unlink(missing_ok=True)
        output.unlink(missing_ok=True)
        raise
    finally:
        shutil.rmtree(checkout, ignore_errors=True)


def admitted_state(
    root: Path,
    collected: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    runtime: str,
    native: Path,
    execution_owner: str,
    verdict_owner: str,
    orchestrator_runtime: str | None = None,
    *,
    required_cards: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Project the collection(s) and verifier's own native record into admission.

    *collected* is one collection, the ordinary case, or more than one — a
    cross-wave repair's own per-wave collections, merged here into the one
    writer union a round produces at most once.
    """
    # The capability floor, live: an admission reads a *verifier's* own native
    # record, and verification never leaves the orchestrator's own runtime.
    launch = admit_capability(
        runtime, "verification", orchestrator_runtime=orchestrator_runtime
    ).adapter.read_verifier(native)
    head = git(root, "rev-parse", "HEAD").decode().strip()
    writers = collection_reaches(
        root, merge_collections(collected), head, required_cards=required_cards
    )
    return {
        "canonical_cwd": str(root.resolve()),
        **(
            {"execution_runtime": runtime, "orchestrator_runtime": orchestrator_runtime}
            if orchestrator_runtime is not None
            else {}
        ),
        "expected_base": head,
        "admission_started_at": launch["issued_at"],
        "no_history_run_id": launch["no_history_run_id"],
        "verifier_resolved_model": launch["accepted_model"],
        "verifier_resolved_effort": launch["accepted_effort"],
        "execution_owner": execution_owner,
        "verdict_owner": verdict_owner,
        "writers": writers,
    }


def add_repair_preflight_arguments(preflight: argparse.ArgumentParser) -> None:
    """Declare `repair-preflight` once, for this tool and `round_close.py`."""
    from tools.round_close import add_budget_amendment_argument

    preflight.add_argument("--root", type=Path, required=True)
    preflight.add_argument("--guide", required=True)
    preflight.add_argument("--verification", required=True)
    preflight.add_argument("--ledger", type=Path, required=True)
    preflight.add_argument("--supplement")
    preflight.add_argument("--cards", required=True)
    preflight.add_argument(
        "--outcome",
        action="append",
        default=[],
        help="exact committed closing report, in queue order",
    )
    preflight.add_argument(
        "--outcome-accounting",
        type=Path,
        help=argparse.SUPPRESS,
    )
    add_budget_amendment_argument(preflight)
    preflight.add_argument(
        "--global-gate-resumption",
        help="exact committed RESUME-nn operator act continuing a GLOBAL_GATE stop",
    )
    preflight.add_argument(
        "--parked",
        action="append",
        default=[],
        metavar="REGISTER#D-NN",
        help=(
            "a committed decision-register entry parking one dirty card (R6); "
            "the attempt omits exactly the parked cards (repeatable)"
        ),
    )
    preflight.add_argument(
        "--evidence-only",
        action="store_true",
        help="admit an evidence-only repair: its final close needs no writer commit",
    )


def run_repair_preflight(args: argparse.Namespace) -> dict[str, Any]:
    """Run the `repair-preflight` either tool parsed with the declaration above."""
    result = repair_preflight(
        args.root.resolve(),
        args.guide,
        args.verification,
        args.ledger,
        args.supplement,
        [card.strip() for card in args.cards.split(",") if card.strip()],
        outcomes=args.outcome,
        parked=args.parked,
        global_gate_resumption=args.global_gate_resumption,
        budget_amendments=args.budget_amendment,
        evidence_only=args.evidence_only,
    )
    if result["launch_admitted"] and not args.evidence_only:
        from tools import wave_driver

        inputs = result["inputs"]
        guide = read_artifact(args.root, inputs["guide"])
        if not is_repair_feedback(guide, inputs["verification"]):
            return result
        cards = [ref.rpartition("#")[2] for ref in result["attempted_cards"]]
        selected = set(map(tier.normalise_card, cards))
        wave = min(
            (
                agent.wave
                for agent in tier.read_plan(wave_driver.plan_reading_text(guide))
                if selected.intersection(agent.cards)
            ),
            default=1,
        )
        result["prepare"] = shlex.join(
            [
                sys.executable,
                str(Path(wave_driver.__file__).resolve()),
                "prepare",
                inputs["guide"],
                str(wave),
                git(args.root, "rev-parse", "HEAD").decode().strip(),
                "--root",
                str(args.root.resolve()),
                "--verification",
                inputs["verification"],
                "--cards",
                ",".join(cards),
                *(
                    ("--measurement-repairs", args.supplement)
                    if args.supplement
                    else ()
                ),
            ]
        )
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    declaration = commands.add_parser("declare")
    declaration.add_argument("--guide", type=Path, required=True)
    declaration.add_argument("--wave", type=int, required=True)
    declaration.add_argument("--calls", type=Path, required=True)
    declaration.add_argument("--output", type=Path, required=True)
    declaration.add_argument(
        "--cards", help="comma-separated card ids: declare only their agents (a repair)"
    )
    native_binding = commands.add_parser("bind-native")
    native_binding.add_argument("--declaration", type=Path, required=True)
    native_binding.add_argument("--agent", required=True)
    native_binding.add_argument("--child-record", type=Path, required=True)
    native_start = commands.add_parser("start-native")
    native_start.add_argument("--declaration", type=Path, required=True)
    native_start.add_argument("--agent", required=True)
    native_start.add_argument("--root", type=Path, required=True)
    native_start.add_argument(
        "--continue", dest="continue_admission", action="store_true"
    )
    snapshot = commands.add_parser("capture")
    snapshot.add_argument("--root", type=Path, required=True)
    snapshot.add_argument("--expected-base", required=True)
    snapshot.add_argument("--agent")
    snapshot.add_argument("--runtime", choices=tuple(RUNTIME_REGISTRY))
    snapshot.add_argument("--record", type=Path)
    snapshot.add_argument("--integration-owner")
    snapshot.add_argument(
        "--unadmitted",
        metavar="DECISION",
        help=(
            "recover a committed writer interval under an approved "
            "operator-decisions-*.md path#Decision act"
        ),
    )
    snapshot.add_argument(
        "--lost",
        metavar="REASON",
        help=(
            "declare a writer the host killed: its workspace is clean at the "
            "expected base and the capture is blocked with no entries; --record "
            "then names an optional partial transcript, retained by digest"
        ),
    )
    gap = commands.add_parser("gap", help="capture one integration-only gap collection")
    gap.add_argument("--root", type=Path, required=True)
    gap.add_argument("--guide", required=True)
    gap.add_argument("--wave", type=int, required=True)
    gap.add_argument("--base", required=True)
    gap.add_argument("--head", required=True)
    gap.add_argument("--owner", required=True)
    gap.add_argument("--output", type=Path, required=True)
    collection = commands.add_parser("collect")
    collection.add_argument("--root", type=Path, required=True)
    collection.add_argument("--guide", type=Path, required=True)
    collection.add_argument("--wave", type=int, required=True)
    collection.add_argument("--capture", type=Path, action="append", required=True)
    collection.add_argument("--admitted-head", required=True)
    collection.add_argument(
        "--cards", help="comma-separated card ids: collect only their agents (a repair)"
    )
    collection.add_argument(
        "--closed-by",
        action="append",
        default=[],
        metavar="CARD=SIBLING",
        help=(
            "declare CARD closed by SIBLING's already-captured bytes, with no "
            "writer or launch record of its own (repeatable)"
        ),
    )
    collection.add_argument(
        "--integration-path",
        action="append",
        default=[],
        metavar="PATH",
        help=(
            "one path the unnamed integration writer is declared to carry "
            "beyond the wave's agent lines and the lifecycle directories; "
            "recorded in the collection under "
            "`integration_declaration`, and repeatable"
        ),
    )
    collection.add_argument(
        "--integration-repair",
        action="append",
        default=[],
        metavar="PATH=REASON",
        help=(
            "the nonempty reason for one --integration-path carried by the "
            "integration owner; repeat once per path and record both under "
            "`integration_repair`"
        ),
    )
    collection.add_argument(
        "--integration-only",
        action="store_true",
        help="collect only unnamed integration captures, alongside prior wave collections",
    )
    collection.add_argument(
        "--diagnose",
        action="store_true",
        help=(
            "on an ownership refusal, emit the structured record naming the "
            "writer, the unadmitted paths, the cards naming them and the minimal "
            "edit that would admit them; the refusal itself is unchanged"
        ),
    )
    dry_run = commands.add_parser("plan-admission")
    dry_run.add_argument("--guide", type=Path, required=True)
    dry_run.add_argument("--root", type=Path, default=Path.cwd())
    dry_run.add_argument("--wave", type=int, required=True)
    dry_run.add_argument("--cards", help="exact selected repair card IDs")
    for command in (collection, dry_run):
        command.add_argument(
            "--failure-register",
            type=Path,
            help="append this refusal's diagnosis to the run's failure register",
        )
        command.add_argument(
            "--observed-against",
            help="the artifact or commit the refusal was observed against",
        )
    historical = commands.add_parser("historical-adjudication")
    historical.add_argument("--root", type=Path, required=True)
    historical.add_argument("--guide", required=True, help="current recovery guide")
    historical.add_argument("--source", required=True, help="exact original source ref")
    historical.add_argument("--card", required=True, help="exact original card ref")
    historical.add_argument(
        "--closure", required=True, help="unchanged historical report"
    )
    historical.add_argument("--reader-scope", required=True)
    historical.add_argument(
        "--draft",
        type=Path,
        help="validate fresh independent adjudication before publication",
    )
    correction = commands.add_parser("measurement-repair")
    correction.add_argument("--root", type=Path, required=True)
    correction.add_argument("--guide", required=True)
    correction.add_argument("--verification", required=True)
    correction.add_argument("--supplement", required=True)
    add_repair_preflight_arguments(commands.add_parser("repair-preflight"))
    for command in (declaration, collection, dry_run):
        command.add_argument(
            "--attempt-context",
            type=Path,
            help="repair-preflight JSON for the whole admitted attempt; worker --cards remain exact",
        )
        command.add_argument(
            "--measurement-repairs",
            help="exact committed same-guide reader repair supplement",
        )
        command.add_argument(
            "--verification", help="exact admitted independent feedback report"
        )
    from tools.round_close import add_budget_amendment_argument

    for command in (declaration, dry_run):
        add_budget_amendment_argument(command)
    admission = commands.add_parser("admitted-state")
    admission.add_argument("--root", type=Path, required=True)
    admission.add_argument("--guide", type=Path)
    admission.add_argument(
        "--cards",
        help="exact admitted repair subset; omitted means every card in the guide plan",
    )
    admission.add_argument(
        "--collected",
        type=Path,
        action="append",
        required=True,
        help="repeatable: a cross-wave repair merges more than one collection",
    )
    admission.add_argument("--probe", action="store_true")
    admission.add_argument("--head")
    admission.add_argument("--runtime", choices=tuple(RUNTIME_REGISTRY))
    admission.add_argument(
        "--orchestrator-runtime",
        choices=tuple(RUNTIME_REGISTRY),
        help="runtime hosting this protected verdict; distinct from --runtime",
    )
    admission.add_argument("--native", type=Path)
    admission.add_argument("--execution-owner")
    admission.add_argument("--verdict-owner")
    admission.add_argument("--output", type=Path)
    reuse = commands.add_parser(
        "gate-reuse",
        help=(
            "exit 0 only when no gate input differs between the committed trees "
            "of --measured and --head; without --implementation-report, --gate "
            "and --command, command, runtime, tool versions and environment are "
            "not checked"
        ),
    )
    reuse.add_argument("--root", type=Path, required=True)
    reuse.add_argument("--measured", required=True)
    reuse.add_argument("--head", default="HEAD")
    reuse.add_argument(
        "--implementation-report",
        help="committed report whose `## Full-gate runs` record is the reused run",
    )
    reuse.add_argument("--gate", help=f"one of {', '.join(FULL_GATE_NAMES)}")
    reuse.add_argument(
        "--command",
        dest="gate_command",
        help="the gate command the verifier would run; compared, never executed",
    )
    reuse.add_argument(
        "--environment",
        type=Path,
        help=(
            "the run's <log>.environment.json from gate-run; with "
            "--implementation-report, re-probe under its recorded selector values"
        ),
    )
    run = commands.add_parser(
        "gate-run",
        help=(
            "run one whole-tree gate over a clean checkout and print its "
            f"{FULL_GATE_RUN_SCHEMA} record; exit 0 only when the gate exited 0"
        ),
    )
    run.add_argument("--root", type=Path, required=True)
    run.add_argument(
        "--gate",
        action="append",
        required=True,
        help=f"repeatable; one of {', '.join(FULL_GATE_NAMES)}",
    )
    run.add_argument("--executable", action="append", default=[])
    run.add_argument("--python", action="append", default=[])
    run.add_argument("--env", action="append", default=[])
    run.add_argument(
        "--check-gitlink",
        action="append",
        default=[],
        help="inspect this materialized gitlink regardless of Git ignore settings",
    )
    run.add_argument("--log", type=Path, required=True)
    run.add_argument(
        "--declared-at",
        metavar="COMMIT",
        help=f"read {INTEGRATION_GATE} at this ancestor of HEAD, not at HEAD",
    )
    run.add_argument("gate_argv", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    cards = (
        [card.strip() for card in args.cards.split(",") if card.strip()]
        if getattr(args, "cards", None)
        else None
    )
    if args.command == "admitted-state":
        if args.probe and args.orchestrator_runtime is not None:
            admission.error(
                "--orchestrator-runtime belongs to the full verifier form, not --probe"
            )
        # The full form keeps every argument it always required; the probe needs
        # only the head it claims, because it reads no verifier.
        required = (
            (("--head", args.head),)
            if args.probe
            else (
                ("--runtime", args.runtime),
                ("--orchestrator-runtime", args.orchestrator_runtime),
                ("--native", args.native),
                ("--execution-owner", args.execution_owner),
                ("--verdict-owner", args.verdict_owner),
                ("--output", args.output),
            )
        )
        missing = [name for name, value in required if value is None]
        if args.guide is None:
            missing.append("--guide")
        if missing:
            admission.error(f"admitted-state needs {', '.join(missing)}")
    if args.command == "plan-admission" and not args.guide.exists():
        args.guide = args.root / args.guide
    register = getattr(args, "failure_register", None)
    if register is not None and not getattr(args, "observed_against", None):
        # Complete or not written: an entry that cannot name what it was observed
        # against is not written at all.
        parser.error("--failure-register needs --observed-against")
    try:
        if (
            getattr(args, "attempt_context", None) is not None
            and getattr(args, "verification", None) is None
        ):
            raise RoundEvidenceError(
                f"attempt context requires exact repair verification; {next_step(ROUTE_DECLARE_REPAIR)}"
            )
        if args.command == "bind-native":
            from tools import codex_native

            result = codex_native.bind(args.declaration, args.agent, args.child_record)
        elif args.command == "start-native":
            result = start_native(
                args.root,
                args.declaration,
                args.agent,
                continue_admission=args.continue_admission,
            )
        elif args.command == "declare":
            result = declare(
                args.guide,
                args.wave,
                read_calls(args.calls),
                args.output,
                cards,
                measurement_repairs=args.measurement_repairs,
                verification=args.verification,
                attempt_context=args.attempt_context,
                budget_amendments=args.budget_amendment,
            )
        elif args.command == "capture":
            result = capture(
                args.root,
                args.expected_base,
                agent=args.agent,
                runtime=args.runtime,
                record=args.record,
                integration_owner=args.integration_owner,
                lost=args.lost,
                unadmitted=args.unadmitted,
            )
        elif args.command == "gap":
            result = {
                "collection": str(
                    gap_collection(
                        args.root,
                        args.guide,
                        args.wave,
                        args.base,
                        args.head,
                        args.owner,
                        args.output,
                    )
                )
            }
        elif args.command == "collect":
            closed = parse_closed_by(args.closed_by)
            if args.verification is not None:
                repair_dispatch_context(
                    args.root.resolve(),
                    args.guide.resolve().relative_to(args.root.resolve()).as_posix(),
                    args.verification,
                    args.measurement_repairs,
                    cards,
                    args.attempt_context,
                    recheck_readers=False,
                    closing=args.integration_only,
                )
            result = generate_round(
                args.root,
                repair_guide_text(
                    args.root,
                    args.guide,
                    args.measurement_repairs,
                    args.verification,
                    recheck_readers=False,
                    wave=None if args.integration_only else args.wave,
                    cards=(
                        [
                            card
                            for card in cards
                            if tier.normalise_card(card) not in closed
                        ]
                        if cards is not None
                        else None
                    ),
                ),
                args.wave,
                [json.loads(path.read_text()) for path in args.capture],
                args.admitted_head,
                cards,
                closed,
                args.integration_path,
                parse_integration_repairs(args.integration_repair),
                integration_only=args.integration_only,
            )
        elif args.command == "plan-admission":
            guide_text = repair_guide_text(
                args.root,
                args.guide,
                args.measurement_repairs,
                args.verification,
                wave=args.wave,
                cards=cards,
            )
            if args.verification is not None:
                repair_dispatch_context(
                    args.root.resolve(),
                    args.guide.resolve().relative_to(args.root.resolve()).as_posix(),
                    args.verification,
                    args.measurement_repairs,
                    cards,
                    args.attempt_context,
                    budget_amendments=args.budget_amendment,
                )
            result = plan_admission(guide_text, args.wave, cards)
            if "## Measurement corrections" in guide_text:
                guide_path = (
                    args.guide.resolve().relative_to(args.root.resolve()).as_posix()
                )
                correction_errors = measurement_correction_errors(
                    args.root.resolve(), guide_path, guide_text
                )
                if correction_errors:
                    corrections, route = untail(correction_errors, ROUTE_PLAN_ADMISSION)
                    raise RoundEvidenceError(f"{corrections}; {next_step(route)}")
            if result["refusals"]:
                print(canonical_json(result), end="")
                readings = []
                for refusal in result["refusals"]:
                    if register is not None:
                        append_failure_row(register, refusal, args.observed_against)
                    reading = (
                        refusal["reading"]
                        if refusal["schema"] == PLAN_OWNERSHIP_OVERLAP_SCHEMA
                        else "the guide's own plan does not admit every path its cards require"
                    )
                    if reading not in readings:
                        readings.append(reading)
                print(
                    f"round evidence blocked: {'; '.join(readings)}; "
                    f"{next_step(ROUTE_PLAN_ADMISSION)}",
                    file=sys.stderr,
                )
                return 1
        elif args.command == "gate-reuse":
            flags = (
                ("--implementation-report", args.implementation_report),
                ("--gate", args.gate),
                ("--command", args.gate_command),
            )
            missing = [flag for flag, value in flags if value is None]
            if len(missing) not in {0, len(flags)}:
                raise RoundEvidenceError(
                    "gate-reuse identity mode needs --implementation-report, "
                    f"--gate and --command; missing {', '.join(missing)}; {next_step(ROUTE_GATE_REUSE)}"
                )
            result = full_gate_reuse(
                args.root,
                args.measured,
                args.head,
                implementation_report=args.implementation_report,
                gate=args.gate,
                command=args.gate_command,
                environment=args.environment,
            )
            if not result["reusable"]:
                print(canonical_json(result), end="")
                return 1
        elif args.command == "gate-run":
            gate_argv = list(args.gate_argv)
            if gate_argv[:1] == ["--"]:
                gate_argv = gate_argv[1:]
            try:
                result = full_gate_run(
                    args.root,
                    args.gate,
                    gate_argv,
                    executables=args.executable,
                    pythons=args.python,
                    environment=args.env,
                    log=args.log,
                    gitlinks=args.check_gitlink,
                    declared_at=args.declared_at,
                )
            except HostGateRefusal as refusal:
                print(f"{refusal.label}: {refusal}", file=sys.stderr)
                return refusal.status
            if result["exit"] != 0:
                print(canonical_json(result), end="")
                return 1
        elif args.command == "historical-adjudication":
            from tools.reader_adjudications import historical_adjudication_subject

            result = historical_adjudication_subject(
                args.root,
                guide=args.guide,
                source=args.source,
                card=args.card,
                closure=args.closure,
                reader_scope=args.reader_scope,
                draft=args.draft,
            )
        elif args.command == "measurement-repair":
            rows = repair_measurement_corrections(
                args.root, args.guide, args.verification, args.supplement
            )
            readers = immutable_readers(rows)
            result = {
                "measurement_corrections": rows,
                **({"immutable_readers": readers} if readers else {}),
            }
        elif args.command == "repair-preflight":
            result = run_repair_preflight(args)
            if not result["launch_admitted"]:
                print(canonical_json(result), end="")
                return 1
        elif args.probe:
            collected = [json.loads(path.read_text()) for path in args.collected]
            result = admitted_probe(
                args.root,
                collected,
                args.head,
                required_cards=admission_cards(args.guide.read_text(), cards) or None,
            )
            if args.output is not None:
                with args.output.open("x", encoding="utf-8") as stream:
                    stream.write(canonical_json(result))
        else:
            collected = [json.loads(path.read_text()) for path in args.collected]
            result = admitted_state(
                args.root,
                collected,
                args.runtime,
                args.native,
                args.execution_owner,
                args.verdict_owner,
                args.orchestrator_runtime,
                required_cards=admission_cards(args.guide.read_text(), cards) or None,
            )
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(canonical_json(result))
    except OwnershipRefusal as error:
        # The refusal stands; what changes is that it leaves with a repair in it.
        if getattr(args, "diagnose", False):
            print(canonical_json(error.diagnosis), end="")
        reason = str(error)
        if register is not None:
            try:
                append_failure_row(register, error.diagnosis, args.observed_against)
            except (OSError, ValueError) as unwritten:
                reason = f"{reason}; failure entry not written: {unwritten}"
        print(f"round evidence blocked: {reason}", file=sys.stderr)
        return 1
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        ProtectedAdmissionError,
        WorkerReceiptError,
    ) as error:
        print(f"round evidence blocked: {error}", file=sys.stderr)
        return 1
    if args.command == "capture" and "unadmitted_writer" in result:
        print(canonical_json(result), end="")
        for adopted in result["unadmitted_writer"]["adopted_paths"]:
            path, reason = adopted["path"], adopted["reason"]
            print(
                "collect flags: "
                + shlex.join(
                    [
                        "--integration-path",
                        path,
                        "--integration-repair",
                        f"{path}={reason}",
                    ]
                ),
                file=sys.stderr,
            )
        return 0
    print(canonical_json(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
