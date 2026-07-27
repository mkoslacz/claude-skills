#!/usr/bin/env python3
"""V4 append-only event graph.

The graph deliberately materializes state from immutable event files on every
read.  It has no registry, no ``latest`` selector and no dependency on a
semantic index.  Events are content-addressed JSON files under
``.review-lineage/v4/events``.  A normal append is a compare-and-swap against
the current event frontier; concurrent worktrees can therefore retain two
heads, which requires an explicit reconciliation event rather than a silent
overwrite.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import os
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:  # Prefer the native advisory lock on Unix hosts.
    import fcntl as _fcntl
except ImportError:  # pragma: no cover - exercised on non-Unix hosts.
    _fcntl = None  # type: ignore[assignment]

try:  # Windows has a stdlib byte-range lock instead of fcntl.
    import msvcrt as _msvcrt
except ImportError:  # pragma: no cover - exercised outside Windows.
    _msvcrt = None  # type: ignore[assignment]


SCHEMA = "review-lineage/v4"
GENESIS = "GENESIS"
EVENTS_DIRECTORY = Path(".review-lineage") / "v4" / "events"
LOCK_FILE = ".append.lock"
INITIALIZATION_TRANSACTION_FILE = ".initialization-recovery.json"
LEGACY_BOOTSTRAP_TRANSACTION_FILE = ".legacy-bootstrap-recovery.json"
LEGACY_BOOTSTRAP_LOCK_FILE = ".legacy-bootstrap.lock"
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{2,127}$")
SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")
GIT_PATTERN = re.compile(r"^git:[0-9a-f]{40}(?:[0-9a-f]{24})?$")
GIT_TREE_PATTERN = re.compile(r"^git-tree:[0-9a-f]{40}(?:[0-9a-f]{24})?$")
TREE_PATTERN = re.compile(r"^tree:sha256:[0-9a-f]{64}$")
RFC3339_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})$")
DOCUMENT_REF_PATTERN = re.compile(
    r"^repo:[A-Za-z0-9._/-]+@(?:git:[0-9a-f]{40}(?:[0-9a-f]{24})?|sha256:[0-9a-f]{64}):[A-Za-z0-9._/-]+$"
)

# Keep the evidence axis closed.  A human-facing word such as "unresolved"
# describes a case result, not the evidence that established it; persisting it
# as an evidence state made consumers handle an open-ended schema.
EVIDENCE_STATES = frozenset({"unverified", "verified", "failed", "flaky", "environmental", "inconclusive"})
ATTEMPT_WORK_STATES = frozenset({"planned", "in_progress", "implemented", "blocked", "abandoned"})
VERIFY_OUTCOMES = frozenset({"passed", "partial", "failed", "flaky", "environmental", "inconclusive"})

# A root admitted from something narrower than a review of the code.  The set is
# closed on purpose: each member is an artifact type that records observations a
# pipeline skill already holds, so a skill can start the graph from what it has
# instead of commissioning an audit.  A plan is deliberately absent — a guide
# states intent nobody observed against code.  A review is absent too, including
# a scoped one: narrowing a review's area list is a scope statement, not a lesser
# kind of evidence, so it produces an ordinary full root and no warning.
ROOT_BOOTSTRAP_SOURCE_KINDS = frozenset(
    {"verification_report", "implementation_report", "delta_review", "session_note"}
)

# Operations that carry earlier work forward. `revert` and `rollback` exist to
# remove it, and `override` says only that a rule was set aside, so none of the
# three can support the inference `heads_carried_into` makes.
# Head moves whose work the later head still carries.  `revert`, `rollback` and
# `override` are absent because the first two exist to remove work and the third
# says only that a rule was set aside.
#
# `observed` is the one that is not an integration at all: an ingress verified a
# snapshot of the tree, found it ahead of `current_refs`, and carried the head in
# its own atomic event.  It belongs here because the code in that tree is
# demonstrably present — the snapshot was rebuilt and compared file by file —
# which is a stronger warrant than `manual_hotfix`, whose only evidence is an
# operator-typed reason string.
CARRY_FORWARD_OPERATIONS = frozenset(
    {"merge", "cherry_pick", "rebase", "manual_hotfix", "observed"}
)

# Artifact types whose findings table may open a case through `findings_observed`.
# Each one is a document whose author looked at real code and wrote down what
# they saw: a review read it, a verification ran it, an implementation built it,
# and a `proposal` names capability the operator observed the code does not have.
# A `guide` is absent and stays absent: it states intent nobody wrote down first,
# so minting a case from it would reconstruct lineage from a plan.
# `merged_review` is absent too — it is presentation over observations that
# already have cases.
#
# `proposal` is the operator's own entry point and deliberately not a review. It
# carries no audit, no area list and no severity model; it is what the operator
# said, written down, finalized and hashed against an exact tree. That last part
# is the whole requirement — a case must trace to immutable bytes bound to a
# snapshot, and dictating those bytes satisfies it exactly as writing a report
# does. What the graph refuses is a case with no artifact behind it at all.
CASE_OPENING_ARTIFACT_TYPES = frozenset(
    {"review", "verification_report", "implementation_report", "proposal"}
)

# Run types whose output was written against real code, and may therefore carry
# an observation. The counterpart of `CASE_OPENING_ARTIFACT_TYPES` on the run
# side, and named once because the two sites that ask this used to disagree: a
# `findings_observed` event from an implementation run passed its own check and
# was then refused by `_apply_observation`, so an implementation report could
# never open a case despite being admitted by every other rule.
OBSERVING_RUN_TYPES = frozenset({"review", "verification", "implementation", "proposal"})

# What a case *is*, which decides what closing it means.  `defect` is something
# wrong: it has a root cause and it closes when the fault is gone.  `capability`
# is something wanted that does not exist yet: it has no root cause to find, and
# it closes when the thing exists and works.
#
# The distinction is recorded because one word was carrying both predicates.
# Every case closed as `verified_resolved`, so a delivered feature was filed as
# a repaired fault, and an attempt over it had to supply a `root_cause_digest`
# for a fault that never existed — a required field whose only honest value was
# a fiction.  Reading such a graph, nobody could tell what had been fixed from
# what had been built.
CASE_KINDS = frozenset({"defect", "capability"})

# The terminal outcome of a successful verification, per kind.  Both are
# verified and both close the case; they differ in what they claim happened.
VERIFIED_OUTCOME_BY_KIND = {"defect": "verified_resolved", "capability": "verified_delivered"}
VERIFIED_OUTCOMES = frozenset(VERIFIED_OUTCOME_BY_KIND.values())

# Outcomes that take a case out of active work, whatever its kind.
INACTIVE_OUTCOMES = frozenset(
    {*VERIFIED_OUTCOMES, "accepted-risk", "deferred", "merged", "duplicate", "split"}
)

# Case kind implied by the artifact type that opened it.  A proposal names
# capability; everything else observed code that exists and reported what was
# wrong with it.
CASE_KIND_BY_ARTIFACT_TYPE = {"proposal": "capability"}


def heads_carried_into(
    head_moves: list[dict[str, Any]], verified_ref_set: list[dict[str, Any]]
) -> list[list[dict[str, Any]]]:
    """Recorded head states whose work the verified ref still carries.

    An attempt is bound to the head its own integration produced, and a later
    round then moves that head on. Every advance is recorded as
    ``expected_head_set -> result_ref_set``, so walking those edges backwards
    from the verified ref reads evidence the ledger holds rather than assuming
    code survived a move nobody witnessed.

    Without it, an attempt integrated in round N became permanently unverifiable
    the moment round N+1 advanced the head — the shape ``/start-impl`` produces
    by construction, since it integrates per round and each integration names
    only that round's attempts.

    This lives beside the projection because both the writer
    (:meth:`Graph._apply_verification`) and the read-only resolver must decide
    it identically; two copies of this rule is how the contradiction it repairs
    got in.
    """

    reached = [verified_ref_set]
    growing = True
    while growing:
        growing = False
        for move in head_moves:
            if move.get("operation") not in CARRY_FORWARD_OPERATIONS:
                continue
            target, previous = move.get("to"), move.get("from")
            if not target or not previous:
                continue
            if not any(ref_sets_equal(target, state) for state in reached):
                continue
            if any(ref_sets_equal(previous, state) for state in reached):
                continue
            reached.append(previous)
            growing = True
    return reached


class LedgerError(RuntimeError):
    """The ledger cannot be trusted or read."""


class GraphError(ValueError):
    """An event violates the V4 graph contract."""


class StaleGraphHead(GraphError):
    """A compare-and-swap precondition no longer matches the event frontier."""


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value: Any) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def events_path(root: Path | str) -> Path:
    return Path(root) / EVENTS_DIRECTORY


def legacy_bootstrap_transaction_path(root: Path | str) -> Path:
    """Return the cutover journal path shared with the legacy bootstrap.

    The journal deliberately lives beside, rather than inside, the active V4
    directory.  A bootstrap can atomically rename that directory into an
    archive, so a journal inside it could disappear exactly when recovery is
    needed most.
    """

    return events_path(root).parent.parent / LEGACY_BOOTSTRAP_TRANSACTION_FILE


def legacy_bootstrap_lock_path(root: Path | str) -> Path:
    """Return the lock shared by normal writers and a legacy cutover.

    It lives outside ``v4/`` so the archived legacy directory stays byte-for-
    byte unchanged while writers still serialize before using ``.append.lock``.
    """

    return events_path(root).parent.parent / LEGACY_BOOTSTRAP_LOCK_FILE


def _open_legacy_bootstrap_lock(root: Path | str) -> Any:
    path = legacy_bootstrap_lock_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=True)
    return path.open("a+")


def _raise_if_legacy_bootstrap_pending(root: Path | str) -> None:
    if legacy_bootstrap_transaction_path(root).exists():
        raise LedgerError("LEGACY_BOOTSTRAP_RECOVERY_REQUIRED")


def event_filename(event_digest: str) -> str:
    """Use a Windows-safe filename while retaining the full digest in JSON."""

    return event_digest.removeprefix("sha256:") + ".json"


def _matches_event_filename(path: Path, event_digest: str) -> bool:
    # Accept the original colon-containing form when reading a Unix-created
    # ledger, but only write the portable hexadecimal form going forward.
    return path.stem in {event_digest, event_digest.removeprefix("sha256:")}


def _error(message: str) -> GraphError:
    return GraphError(message)


def require_id(value: Any, label: str) -> str:
    if not isinstance(value, str) or not ID_PATTERN.fullmatch(value):
        raise _error(f"INVALID_ID:{label}")
    return value


def require_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _error(f"MISSING_REF:{label}")
    return value


def reject_dynamic(value: str, label: str) -> None:
    lowered = value.lower()
    if any(token in lowered for token in ("latest", "@head", " head", "/head", "branch:", "ref:main", "ref:master")):
        raise _error(f"DYNAMIC_REF:{label}")
    if value in {"HEAD", "main", "master"}:
        raise _error(f"DYNAMIC_REF:{label}")


def require_immutable_ref(value: Any, label: str, *, kind: str) -> str:
    text = require_string(value, label)
    reject_dynamic(text, label)
    matches = {
        "head": GIT_PATTERN.fullmatch(text) or SHA256_PATTERN.fullmatch(text),
        "tree": GIT_TREE_PATTERN.fullmatch(text) or TREE_PATTERN.fullmatch(text),
        "content": SHA256_PATTERN.fullmatch(text),
    }
    if not matches[kind]:
        raise _error(f"IMMUTABLE_REF_REQUIRED:{label}")
    return text


def revision_key(revision: dict[str, Any]) -> tuple[str, str]:
    return (revision["repo_id"], revision["component"])


def revision_signature(ref_set: list[dict[str, Any]]) -> tuple[tuple[str, str, str, str, str], ...]:
    return tuple(
        sorted(
            (
                item["repo_id"],
                item["component"],
                item["head"],
                item["tree"],
                item["content_digest"],
            )
            for item in ref_set
        )
    )


def validate_ref_set(value: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not value:
        raise _error(f"MISSING_REF:{label}")
    refs: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for index, raw in enumerate(value):
        if not isinstance(raw, dict):
            raise _error(f"MISSING_REF:{label}[{index}]")
        repo_id = require_id(raw.get("repo_id"), f"{label}[{index}].repo_id")
        component = require_string(raw.get("component"), f"{label}[{index}].component")
        if component in {".", ".."} or component.startswith("/") or ".." in component.split("/"):
            raise _error(f"INVALID_COMPONENT:{label}[{index}].component")
        ref = {
            "repo_id": repo_id,
            "component": component,
            "head": require_immutable_ref(raw.get("head"), f"{label}[{index}].head", kind="head"),
            "tree": require_immutable_ref(raw.get("tree"), f"{label}[{index}].tree", kind="tree"),
            "content_digest": require_immutable_ref(
                raw.get("content_digest"), f"{label}[{index}].content_digest", kind="content"
            ),
        }
        key = revision_key(ref)
        if key in seen:
            raise _error(f"DUPLICATE_REF:{label}:{repo_id}:{component}")
        seen.add(key)
        refs.append(ref)
    return sorted(refs, key=revision_key)


def ref_sets_equal(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> bool:
    return revision_signature(left) == revision_signature(right)


def ref_set_matches_current(ref_set: list[dict[str, Any]], current: dict[tuple[str, str], dict[str, Any]]) -> bool:
    for ref in ref_set:
        existing = current.get(revision_key(ref))
        if existing is None or revision_signature([existing]) != revision_signature([ref]):
            return False
    return True


def ref_set_is_current_or_carried_forward(
    ref_set: list[dict[str, Any]],
    current: dict[tuple[str, str], dict[str, Any]],
    head_moves: list[dict[str, Any]],
) -> bool:
    """Whether code observed at ``ref_set`` still exists at the current head.

    A document that observed code is registered at the ref it observed, and
    every later pipeline step moves the head. Read as strict currency, an
    observation is therefore admissible at exactly one frontier — which made a
    registered report's findings admissible only in the moment before anything
    else happened, and permanently inadmissible afterwards.

    The ledger already holds the answer. Every advance is recorded as
    ``expected_head_set -> result_ref_set``, so :func:`heads_carried_into` walks
    those edges backwards from the current head and reaches exactly the states
    whose work the current head still carries. ``revert``, ``rollback`` and
    ``override`` are absent from :data:`CARRY_FORWARD_OPERATIONS`, so a ref
    reachable only through one of them is still refused: that code was removed,
    and an observation of it no longer describes the tree.

    The current-head test stays as the first answer rather than being replaced
    by the walk. It matches per-component, so a ref set naming a subset of a
    multi-repository graph passes it today; the walk compares whole recorded
    states and would not. Keeping both makes this strictly wider than what it
    replaces, which is what lets every ledger that loads today still load.

    Both the ingress precheck and :meth:`Graph._apply_observation` must decide
    this identically — the same reason :func:`heads_carried_into` is shared with
    the resolver, and the reason it is one function here rather than two.
    """

    if ref_set_matches_current(ref_set, current):
        return True
    return any(
        ref_sets_equal(ref_set, state)
        for state in heads_carried_into(head_moves, list(current.values()))
    )


def ref_snapshot_signature(current: dict[tuple[str, str], dict[str, Any]]) -> tuple[tuple[str, str, str, str, str], ...]:
    """Return a deterministic signature for one causal code-head snapshot."""

    return revision_signature(list(current.values()))


def validate_document_ref(value: Any, label: str) -> str:
    text = require_string(value, label)
    reject_dynamic(text, label)
    if text.lower().startswith("artifact://"):
        raise _error(f"ARTIFACT_HANDLE_NOT_ID:{label}")
    if not DOCUMENT_REF_PATTERN.fullmatch(text):
        raise _error(f"IMMUTABLE_REF_REQUIRED:{label}")
    repo_and_path = text.removeprefix("repo:")
    repository_locator, relative_path = repo_and_path.rsplit(":", 1)
    repo_key = repository_locator.rsplit("@", 1)[0]
    if (
        repo_key.startswith("/")
        or relative_path.startswith(("/", "./"))
        or not relative_path
        or any(part in {"", ".", ".."} for part in repo_key.split("/"))
        or any(part in {"", ".", ".."} for part in relative_path.split("/"))
    ):
        raise _error(f"HOST_PATH_FORBIDDEN:{label}")
    return text


def validate_digest(value: Any, label: str) -> str:
    return require_immutable_ref(value, label, kind="content")


def validate_root_bootstrap(value: Any, label: str) -> dict[str, str]:
    """Validate the marker that says this root came from partial material.

    Two fields and no more.  ``source_kind`` is closed so a consumer can branch
    on it, and ``reason`` is required because the warning this produces is read
    by a person deciding whether to commission the full review it recommends —
    "partial" alone does not tell them what was missing.
    """

    if not isinstance(value, dict):
        raise _error(f"INVALID_ROOT_BOOTSTRAP:{label}")
    if set(value) != {"source_kind", "reason"}:
        raise _error(f"INVALID_ROOT_BOOTSTRAP:{label}")
    source_kind = require_string(value.get("source_kind"), f"{label}.source_kind")
    if source_kind not in ROOT_BOOTSTRAP_SOURCE_KINDS:
        raise _error(f"UNKNOWN_ROOT_BOOTSTRAP_SOURCE_KIND:{source_kind}")
    reason = require_string(value.get("reason"), f"{label}.reason")
    return {"source_kind": source_kind, "reason": reason.strip()}


def normalize_heads(value: Iterable[str] | str | None) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        values = [item for item in value.split(",") if item]
    else:
        values = list(value)
    normalized_values: list[str] = []
    for head in values:
        if head == GENESIS:
            normalized_values.append(head)
        else:
            normalized_values.append(require_id(head, "expected_graph_heads"))
    normalized = tuple(sorted(set(normalized_values)))
    if not normalized:
        return ()
    if normalized == (GENESIS,):
        return normalized
    if GENESIS in normalized:
        raise _error("INVALID_EXPECTED_HEADS")
    return normalized


@dataclass
class Graph:
    """Materialized view of the immutable event graph."""

    events: dict[str, dict[str, Any]]
    topological_order: list[str]
    heads: tuple[str, ...]
    project: dict[str, str] | None = None
    repositories: dict[str, dict[str, Any]] = field(default_factory=dict)
    runs: dict[str, dict[str, Any]] = field(default_factory=dict)
    artifacts: dict[str, dict[str, Any]] = field(default_factory=dict)
    cases: dict[str, dict[str, Any]] = field(default_factory=dict)
    observations: dict[str, dict[str, Any]] = field(default_factory=dict)
    review_projections: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    # A merged report is a presentation layer over source observations.  It
    # must retain those source rows without manufacturing a new observation or
    # changing any case relationship/state.
    merge_projections: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    attempts: dict[str, dict[str, Any]] = field(default_factory=dict)
    current_refs: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    # A code-head projection belongs to an event frontier, not to the graph as
    # a whole. Keeping one snapshot per event lets independently-created
    # worktree branches remain valid until reconciliation joins them.
    event_ref_snapshots: dict[str, dict[tuple[str, str], dict[str, Any]]] = field(default_factory=dict)
    active_parent_ref_snapshots: tuple[dict[tuple[str, str], dict[str, Any]], ...] = ()
    active_parent_event_ids: tuple[str, ...] = ()
    active_event_id: str | None = None
    case_edges: dict[str, set[str]] = field(default_factory=dict)
    artifact_edges: dict[str, set[str]] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    # For an unresolved semantic branch conflict, only a state actually
    # asserted by one causal parent may be selected during reconciliation.
    state_conflict_options: dict[str, set[str]] = field(default_factory=dict)
    project_registered: bool = False
    # Set by the one root ingest that declared it; never cleared, because a
    # later full review does not retroactively make the root a full one.
    root_bootstrap: dict[str, str] | None = None
    # Every applied head advance, in application order: `from` -> `to` under one
    # operation. Recorded during projection rather than read from `events`,
    # because `events` is the whole index and would expose moves this projection
    # has not applied yet. `heads_carried_into` is the only reader.
    head_moves: list[dict[str, Any]] = field(default_factory=list)

    def _require_project(self, event: dict[str, Any]) -> None:
        project = event["project"]
        if event["event_type"] != "project_registered" and not self.project_registered:
            raise _error("PROJECT_REGISTERED_FIRST")
        if self.project is None:
            self.project = project
            return
        if project != self.project:
            raise _error("PROJECT_MISMATCH")

    def _case(self, case_id: Any) -> dict[str, Any]:
        normalized = require_id(case_id, "case_id")
        if normalized not in self.cases:
            raise _error(f"MISSING_REF:case:{normalized}")
        return self.cases[normalized]

    def _artifact(self, artifact_id: Any) -> dict[str, Any]:
        normalized = require_id(artifact_id, "artifact_id")
        if normalized not in self.artifacts:
            raise _error(f"MISSING_REF:artifact:{normalized}")
        return self.artifacts[normalized]

    def _run(self, run_id: Any) -> dict[str, Any]:
        normalized = require_id(run_id, "run_id")
        if normalized not in self.runs:
            raise _error(f"MISSING_REF:run:{normalized}")
        return self.runs[normalized]

    def _attempt(self, attempt_id: Any) -> dict[str, Any]:
        normalized = require_id(attempt_id, "attempt_id")
        if normalized not in self.attempts:
            raise _error(f"MISSING_REF:attempt:{normalized}")
        return self.attempts[normalized]

    def _require_registered_ref_set(self, ref_set: list[dict[str, Any]], label: str) -> None:
        """Reject refs that do not name a registered repo/component.

        A V4 ledger may govern several repositories, but it must never turn an
        arbitrary `repo_id` string into authoritative lineage merely because a
        syntactically valid digest was supplied.
        """

        for ref in ref_set:
            repository = self.repositories.get(ref["repo_id"])
            if repository is None:
                raise _error(f"MISSING_REF:registered_repo:{ref['repo_id']}")
            components = {
                revision_key(registered_ref) for registered_ref in repository["initial_ref_set"]
            }
            if revision_key(ref) not in components:
                raise _error(
                    "MISSING_REF:registered_component:"
                    + ref["repo_id"]
                    + ":"
                    + ref["component"]
                )

    def _require_scope_for_ref_set(self, ref_set: list[dict[str, Any]], label: str) -> None:
        actual = {(item["repo_id"], item["component"]) for item in self._active_scope}
        expected = {revision_key(ref) for ref in ref_set}
        if actual != expected:
            raise _error(f"SCOPE_REF_MISMATCH:{label}")

    def apply(self, event: dict[str, Any]) -> None:
        self._require_project(event)
        self.active_event_id = event["event_id"]
        event_type = event["event_type"]
        payload = event["payload"]
        self._active_scope = tuple(event["scope"])
        if event_type == "project_registered":
            if event["parents"]:
                raise _error("PROJECT_ROOT_HAS_PARENTS")
            if self.project_registered:
                raise _error("PROJECT_REGISTERED_TWICE")
            self.project_registered = True
            return
        if not event["parents"]:
            raise _error("EVENT_WITHOUT_CAUSAL_PARENT")
        if event_type == "repository_registered":
            self._apply_repository(payload)
        elif event_type == "repository_component_registered":
            self._apply_repository_component(payload)
        elif event_type == "run_recorded":
            self._apply_run(payload)
        elif event_type == "artifact_registered":
            self._apply_artifact(payload)
        elif event_type == "review_ingested":
            self._apply_review_ingested(payload)
        elif event_type == "findings_observed":
            self._apply_findings_observed(payload)
        elif event_type == "review_merged":
            self._apply_review_merged(payload)
        elif event_type == "case_opened":
            self._apply_case_opened(payload)
        elif event_type == "case_related":
            self._apply_case_relation(payload)
        elif event_type == "observation_recorded":
            self._apply_observation(payload)
        elif event_type == "attempt_started":
            self._apply_attempt_started(payload)
        elif event_type == "attempt_progressed":
            self._apply_attempt_progressed(payload)
        elif event_type == "integration_recorded":
            self._apply_integration(payload)
        elif event_type == "reconciliation_recorded":
            self._apply_reconciliation(payload)
        elif event_type == "verification_recorded":
            self._apply_verification(payload)
        elif event_type == "case_outcome_recorded":
            self._apply_case_outcome(payload)
        elif event_type == "release_recorded":
            self._apply_release(payload)
        else:
            raise _error(f"UNKNOWN_EVENT:{event_type}")

    def _apply_run(self, payload: dict[str, Any]) -> None:
        run_id = require_id(payload.get("run_id"), "run_id")
        if run_id in self.runs:
            raise _error(f"DUPLICATE_ID:run:{run_id}")
        run_type = require_string(payload.get("run_type"), "run.run_type")
        if run_type not in {
            "review",
            "merge",
            "planning",
            "implementation",
            "verification",
            "integration",
            "release",
            "proposal",
        }:
            raise _error("INVALID_RUN_TYPE")
        ref_set = validate_ref_set(payload.get("ref_set"), "run.ref_set")
        self._require_registered_ref_set(ref_set, "run.ref_set")
        self._require_scope_for_ref_set(ref_set, "run.ref_set")
        input_artifact_ids = payload.get("input_artifact_ids", [])
        if not isinstance(input_artifact_ids, list):
            raise _error("MISSING_REF:run.input_artifact_ids")
        for artifact_id in input_artifact_ids:
            self._artifact(artifact_id)
        status = require_string(payload.get("status"), "run.status")
        if status not in {"completed", "partial", "blocked", "inconclusive"}:
            raise _error("INVALID_RUN_STATUS")
        self.runs[run_id] = {
            "run_type": run_type,
            "ref_set": ref_set,
            "input_artifact_ids": tuple(input_artifact_ids),
            "status": status,
        }

    def _apply_repository(self, payload: dict[str, Any]) -> None:
        repo_id = require_id(payload.get("repo_id"), "repo_id")
        if repo_id in self.repositories:
            raise _error(f"DUPLICATE_ID:repo:{repo_id}")
        repo_key = require_string(payload.get("repo_key"), "repo_key")
        reject_dynamic(repo_key, "repo_key")
        initial_ref_set = validate_ref_set(payload.get("initial_ref_set"), "initial_ref_set")
        self._require_scope_for_ref_set(initial_ref_set, "initial_ref_set")
        for ref in initial_ref_set:
            if ref["repo_id"] != repo_id:
                raise _error("REPO_SCOPE_MISMATCH")
            self.current_refs[revision_key(ref)] = ref
        self.repositories[repo_id] = {"repo_key": repo_key, "initial_ref_set": initial_ref_set}

    def _apply_repository_component(self, payload: dict[str, Any]) -> None:
        repo_id = require_id(payload.get("repo_id"), "repository_component.repo_id")
        repository = self.repositories.get(repo_id)
        if repository is None:
            raise _error(f"MISSING_REF:registered_repo:{repo_id}")
        ref_set = validate_ref_set(payload.get("initial_ref_set"), "repository_component.initial_ref_set")
        self._require_scope_for_ref_set(ref_set, "repository_component.initial_ref_set")
        existing_keys = {revision_key(ref) for ref in repository["initial_ref_set"]}
        for ref in ref_set:
            if ref["repo_id"] != repo_id:
                raise _error("REPO_SCOPE_MISMATCH")
            if revision_key(ref) in existing_keys:
                raise _error("DUPLICATE_REGISTERED_COMPONENT")
            self.current_refs[revision_key(ref)] = ref
        repository["initial_ref_set"] = sorted(
            [*repository["initial_ref_set"], *ref_set], key=revision_key
        )

    def _apply_artifact(self, payload: dict[str, Any], *, allow_merged_review: bool = False) -> None:
        artifact_id = require_id(payload.get("artifact_id"), "artifact_id")
        if artifact_id in self.artifacts:
            raise _error(f"DUPLICATE_ID:artifact:{artifact_id}")
        artifact_type = require_string(payload.get("artifact_type"), "artifact_type")
        if artifact_type not in {
            "review",
            "merged_review",
            "guide",
            "implementation_report",
            "integration_receipt",
            "verification_report",
            "release_receipt",
            "legacy",
            "proposal",
        }:
            raise _error("INVALID_ARTIFACT_TYPE")
        if artifact_type == "merged_review" and not allow_merged_review:
            raise _error("MERGED_REVIEW_REQUIRES_INGRESS")
        document_ref = validate_document_ref(payload.get("document_ref"), "document_ref")
        content_digest = validate_digest(payload.get("content_digest"), "content_digest")
        ref_set = validate_ref_set(payload.get("ref_set"), "artifact.ref_set")
        self._require_registered_ref_set(ref_set, "artifact.ref_set")
        self._require_scope_for_ref_set(ref_set, "artifact.ref_set")
        run_id = payload.get("run_id")
        run: dict[str, Any] | None = None
        expected_run_types = {
            "review": {"review"},
            "merged_review": {"merge"},
            "guide": {"planning"},
            "implementation_report": {"implementation"},
            "integration_receipt": {"integration"},
            "verification_report": {"verification"},
            "release_receipt": {"release"},
            "legacy": {"review"},
            "proposal": {"proposal"},
        }
        if run_id is None:
            if artifact_type != "legacy":
                raise _error("ARTIFACT_REQUIRES_RUN")
        else:
            run = self._run(run_id)
            if run["run_type"] not in expected_run_types[artifact_type]:
                raise _error("ARTIFACT_RUN_TYPE_MISMATCH")
            if not ref_sets_equal(run["ref_set"], ref_set):
                raise _error("ARTIFACT_RUN_REF_MISMATCH")
        based_on = payload.get("based_on", [])
        if not isinstance(based_on, list):
            raise _error("MISSING_REF:artifact.based_on")
        targets: list[str] = []
        for target in based_on:
            target_id = require_id(target, "artifact.based_on")
            self._artifact(target_id)
            targets.append(target_id)
        based_on_ids = tuple(targets)
        supersedes = payload.get("supersedes")
        if supersedes is not None:
            supersedes = require_id(supersedes, "artifact.supersedes")
            self._artifact(supersedes)
            targets.append(supersedes)
        guide_case_ids: tuple[str, ...] | None = None
        guide_source_artifact_ids: tuple[str, ...] | None = None
        source_artifact_ids: tuple[str, ...] | None = None
        if artifact_type == "merged_review":
            raw_source_ids = payload.get("source_artifact_ids")
            if not isinstance(raw_source_ids, list) or len(raw_source_ids) < 2:
                raise _error("MISSING_REF:merged_review.source_artifact_ids")
            source_artifact_ids = tuple(
                sorted({require_id(item, "merged_review.source_artifact_ids") for item in raw_source_ids})
            )
            if len(source_artifact_ids) != len(raw_source_ids):
                raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")
            if tuple(sorted(based_on_ids)) != source_artifact_ids:
                raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_MISMATCH")
            if run is None or tuple(sorted(run["input_artifact_ids"])) != source_artifact_ids:
                raise _error("MERGED_REVIEW_INPUT_MISMATCH")
            for source_artifact_id in source_artifact_ids:
                source_artifact = self._artifact(source_artifact_id)
                if source_artifact["artifact_type"] != "review":
                    raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_TYPE_MISMATCH")
                source_run_id = source_artifact.get("run_id")
                if source_run_id is None or self._run(source_run_id)["run_type"] != "review":
                    raise _error("MERGED_REVIEW_SOURCE_RUN_TYPE_MISMATCH")
                if not ref_sets_equal(source_artifact["ref_set"], ref_set):
                    raise _error("MERGED_REVIEW_SOURCE_REF_MISMATCH")
        elif artifact_type == "guide":
            raw_case_ids = payload.get("case_ids")
            if not isinstance(raw_case_ids, list) or not raw_case_ids:
                raise _error("MISSING_REF:guide.case_ids")
            guide_case_ids = tuple(sorted({require_id(case_id, "guide.case_ids") for case_id in raw_case_ids}))
            if len(guide_case_ids) != len(raw_case_ids):
                raise _error("DUPLICATE_CASE_IN_GUIDE")
            for case_id in guide_case_ids:
                case = self._case(case_id)
                if case["outcome"] in INACTIVE_OUTCOMES:
                    raise _error(f"CASE_NOT_ACTIVE:{case_id}")
            raw_source_ids = payload.get("source_artifact_ids")
            if not isinstance(raw_source_ids, list) or not raw_source_ids:
                raise _error("MISSING_REF:guide.source_artifact_ids")
            guide_source_artifact_ids = tuple(sorted({require_id(item, "guide.source_artifact_ids") for item in raw_source_ids}))
            if len(guide_source_artifact_ids) != len(raw_source_ids):
                raise _error("DUPLICATE_SOURCE_ARTIFACT_IN_GUIDE")
            if tuple(sorted(based_on_ids)) != guide_source_artifact_ids:
                raise _error("GUIDE_SOURCE_ARTIFACT_MISMATCH")
            if run is None or tuple(sorted(run["input_artifact_ids"])) != guide_source_artifact_ids:
                raise _error("GUIDE_PLANNING_INPUT_MISMATCH")
            for source_artifact_id in guide_source_artifact_ids:
                source_artifact = self._artifact(source_artifact_id)
                if source_artifact["artifact_type"] not in {"review", "merged_review", "verification_report", "legacy"}:
                    raise _error("GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH")
                if not ref_sets_equal(source_artifact["ref_set"], ref_set):
                    raise _error("GUIDE_SOURCE_REF_MISMATCH")
            merged_source_artifacts = [
                source_artifact_id
                for source_artifact_id in guide_source_artifact_ids
                if self._artifact(source_artifact_id)["artifact_type"] == "merged_review"
            ]
            for merged_artifact_id in merged_source_artifacts:
                merged_artifact = self._artifact(merged_artifact_id)
                raw_sources = merged_artifact.get("source_artifact_ids") or ()
                if not set(raw_sources).issubset(guide_source_artifact_ids):
                    raise _error("GUIDE_MERGED_SOURCE_SET_MISMATCH")
            for case_id in guide_case_ids:
                case = self._case(case_id)
                observed = any(
                    observation["case_id"] == case_id
                    and observation["artifact_id"] in guide_source_artifact_ids
                    and self._artifact(observation["artifact_id"])["artifact_type"] != "merged_review"
                    and ref_sets_equal(observation["ref_set"], ref_set)
                    for observation in self.observations.values()
                )
                if not observed and not case["history_incomplete"]:
                    raise _error("GUIDE_CASE_SOURCE_OBSERVATION_MISSING")
                for merged_artifact_id in merged_source_artifacts:
                    projections = [
                        projection
                        for (artifact_id, _), projection in self.merge_projections.items()
                        if artifact_id == merged_artifact_id and case_id in projection["case_ids"]
                    ]
                    if not projections and not case["history_incomplete"]:
                        raise _error("GUIDE_CASE_MERGE_PROJECTION_MISSING")
                    if projections and not any(
                        source["case_id"] == case_id
                        and source["source_artifact_id"] in guide_source_artifact_ids
                        for projection in projections
                        for source in projection["source_observations"]
                    ):
                        raise _error("GUIDE_CASE_MERGE_SOURCE_OBSERVATION_MISSING")
        self.artifact_edges[artifact_id] = set(targets)
        self.artifacts[artifact_id] = {
            "artifact_type": artifact_type,
            "document_ref": document_ref,
            "content_digest": content_digest,
            "ref_set": ref_set,
            "based_on": tuple(targets),
            "run_id": run_id,
            "case_ids": guide_case_ids,
            "source_artifact_ids": source_artifact_ids if artifact_type == "merged_review" else guide_source_artifact_ids,
            "retrieval_handle": payload.get("retrieval_handle"),
        }

    def _apply_observed_movement(
        self, movement: Any, source_ref_set: Any
    ) -> None:
        """Carry the head onto a tree this ingress verified, in the same event.

        This exists because `current_refs` moved only on integration, while
        *everything* moves the working tree — a hand edit, a merge, and most
        often the pipeline's own documentation writes.  So the graph fell behind
        after nearly every session, and the next flow of any kind had to append a
        three-event `manual_hotfix` movement record before it could do its job.
        The treadmill was the visible cost.  The real one was worse: those
        records assert nothing.  A movement's only evidence is a reason string
        somebody typed, so a ledger accumulating them is accumulating unfalsifiable
        prose, and the pressure to skip them is a pressure to lie by omission.

        An ingress already holds strictly better evidence.  It rebuilt a
        canonical snapshot and compared it to the tree file by file, so it knows
        precisely what is there.  Recording that is not a weaker claim than a
        movement record — it is the same claim with a verification behind it.

        Three conditions keep it narrow, and each rules out a state where
        carrying the head would assert something unknown:

        * **Exactly one head.** More than one is competing worktrees, which is
          reconciliation and needs a human decision about which line wins.
        * **`expected_head_set` equals `current_refs`.** The caller states the
          head it believes it is standing on, so a request written before an
          earlier move is refused instead of silently retargeted.
        * **`result_ref_set` equals the ref set of the artifact being ingested.**
          The new head can only ever be the tree this ingress actually verified;
          there is no way to name some other revision.

        It claims no repair, names no case, carries no attempt, and closes
        nothing.  It records that code arrived — which is exactly, and only, what
        a movement record ever recorded.
        """

        if movement is None:
            return
        if not isinstance(movement, dict):
            raise _error("INVALID_OBSERVED_MOVEMENT")
        expected = validate_ref_set(movement.get("expected_head_set"), "observed_movement.expected_head_set")
        result = validate_ref_set(movement.get("result_ref_set"), "observed_movement.result_ref_set")
        # What the movement *claims* is checked before where it points.  These
        # two say the block is not a movement at all; a registration error would
        # otherwise mask them and report the wrong problem.
        if not isinstance(source_ref_set, list) or not ref_sets_equal(result, source_ref_set):
            raise _error("OBSERVED_MOVEMENT_MUST_EQUAL_VERIFIED_SOURCE")
        self._require_registered_ref_set(expected, "observed_movement.expected_head_set")
        self._require_registered_ref_set(result, "observed_movement.result_ref_set")
        self._require_scope_for_ref_set(result, "observed_movement.result_ref_set")
        if ref_sets_equal(expected, result):
            # Nothing moved.  Recording it would put a permanent claim that code
            # arrived into an append-only ledger on the strength of a caller not
            # having checked, which is the identity movement the contract warns
            # about at length.
            raise _error("OBSERVED_MOVEMENT_IS_IDENTITY")
        if not ref_set_matches_current(expected, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:observed_movement.expected_head_set")
        for ref in result:
            self.current_refs[revision_key(ref)] = ref
        self.head_moves.append({"operation": "observed", "from": expected, "to": result})

    def _apply_review_ingested(self, payload: dict[str, Any]) -> None:
        """Apply one atomic root/re-review ingress receipt.

        A review producer finalizes its Markdown first, hashes it outside the
        document, then emits this one append-only event.  The event materializes
        the familiar run/artifact/case/observation entities together so a crash
        cannot leave a report looking like a legal planning source with only
        half of its evidence graph present.
        """

        # Read before anything is applied: once this event's own artifact is in
        # the graph, "is there already a review here" can no longer be asked.
        bootstrap = payload.get("bootstrap_provenance")
        if bootstrap is not None:
            if self.root_bootstrap is not None or any(
                artifact["artifact_type"] in {"review", "merged_review"} for artifact in self.artifacts.values()
            ):
                raise _error("BOOTSTRAP_PROVENANCE_ONLY_ON_ROOT_INGEST")
            self.root_bootstrap = validate_root_bootstrap(bootstrap, "review_ingress.bootstrap_provenance")

        run_payload = payload.get("run")
        artifact_payload = payload.get("artifact")
        if not isinstance(run_payload, dict) or not isinstance(artifact_payload, dict):
            raise _error("INVALID_REVIEW_INGRESS")
        self._apply_observed_movement(payload.get("observed_movement"), run_payload.get("ref_set"))
        self._apply_run(run_payload)
        if artifact_payload.get("run_id") != run_payload.get("run_id"):
            raise _error("REVIEW_INGRESS_ARTIFACT_RUN_MISMATCH")
        self._apply_artifact(artifact_payload)
        artifact_id = require_id(artifact_payload.get("artifact_id"), "review_ingress.artifact_id")
        run_id = require_id(run_payload.get("run_id"), "review_ingress.run_id")
        self._apply_case_operations(payload.get("case_operations", []), artifact_id=artifact_id, run_id=run_id)

    def _apply_case_operations(
        self, raw_operations: Any, *, artifact_id: str, run_id: str
    ) -> None:
        """Open, match and observe cases for one already-resolved artifact/run.

        Shared by `review_ingested`, which registers its artifact in the same
        event, and `findings_observed`, which points at an artifact already on
        the graph.  The dedup, match verdict and related-case rules are the
        reason it is shared: two copies would let the same finding open two
        cases depending on which door it came through.
        """

        if not isinstance(raw_operations, list):
            raise _error("INVALID_REVIEW_INGRESS_CASE_OPERATIONS")
        seen_keys: set[str] = set()
        for raw in raw_operations:
            if not isinstance(raw, dict):
                raise _error("INVALID_REVIEW_INGRESS_CASE_OPERATION")
            producer_key = require_string(raw.get("producer_key"), "review_ingress.producer_key")
            if producer_key in seen_keys:
                raise _error("DUPLICATE_REVIEW_PRODUCER_KEY")
            seen_keys.add(producer_key)
            match = require_string(raw.get("match"), "review_ingress.match")
            if match not in {"new", "exact", "related", "regression"}:
                raise _error("INVALID_REVIEW_MATCH")
            case_id = require_id(raw.get("case_id"), "review_ingress.case_id")
            fingerprint = validate_digest(raw.get("fingerprint"), "review_ingress.fingerprint")
            if match in {"new", "related"}:
                case_payload = raw.get("case")
                if not isinstance(case_payload, dict) or case_payload.get("case_id") != case_id:
                    raise _error("REVIEW_INGRESS_CASE_PAYLOAD_MISMATCH")
                if case_payload.get("fingerprint") != fingerprint:
                    raise _error("REVIEW_INGRESS_FINGERPRINT_MISMATCH")
                if any(case["fingerprint"] == fingerprint for case in self.cases.values()):
                    raise _error("CASE_FINGERPRINT_ALREADY_EXISTS")
                self._apply_case_opened(case_payload)
                related_case_ids = raw.get("related_case_ids", [])
                if match == "related":
                    if not isinstance(related_case_ids, list) or not related_case_ids:
                        raise _error("RELATED_CASE_TARGET_REQUIRED")
                    for related_case_id in related_case_ids:
                        if require_id(related_case_id, "review_ingress.related_case_id") == case_id:
                            raise _error("INVALID_RELATED_CASE_TARGET")
                        self._case(related_case_id)
                elif related_case_ids:
                    raise _error("UNEXPECTED_RELATED_CASE_TARGET")
            else:
                case = self._case(case_id)
                if case["fingerprint"] != fingerprint:
                    raise _error("REVIEW_INGRESS_FINGERPRINT_MISMATCH")
                if match == "regression" and case["outcome"] not in VERIFIED_OUTCOMES:
                    raise _error("REGRESSION_REQUIRES_VERIFIED_RESOLVED_CASE")
                if match == "exact" and case["outcome"] in VERIFIED_OUTCOMES:
                    raise _error("VERIFIED_CASE_REQUIRES_REGRESSION_MATCH")
            observation = raw.get("observation")
            if not isinstance(observation, dict):
                raise _error("REVIEW_INGRESS_OBSERVATION_REQUIRED")
            expected_status = "regressed" if match == "regression" else "open"
            if observation.get("artifact_id") != artifact_id or observation.get("run_id") != run_id:
                raise _error("REVIEW_INGRESS_OBSERVATION_PROVENANCE_MISMATCH")
            if observation.get("case_id") != case_id or observation.get("status") != expected_status:
                raise _error("REVIEW_INGRESS_OBSERVATION_STATE_MISMATCH")
            self._apply_observation(observation)
            self.review_projections[(artifact_id, producer_key)] = {
                "case_id": case_id,
                "match": match,
                "related_case_ids": tuple(raw.get("related_case_ids", [])),
                "observation_id": observation.get("observation_id"),
            }

    def _apply_findings_observed(self, payload: dict[str, Any]) -> None:
        """Open cases from the findings table of an already-registered artifact.

        The authority to open a case belongs to the artifact that observed the
        code, never to the skill holding it.  `review_ingested` bundles that
        authority with the artifact's own registration because a review creates
        both at once; here the artifact is already on the graph — a verification
        report, an implementation report, a delta review — and only its findings
        still need admitting.

        Without this, a finding measured by running the tree had no route to
        becoming a case unless it happened to arrive at `GENESIS`, and
        `/impl-guide` was left with a source report it could read and could not
        plan.  What stays forbidden is unchanged: a *guide's own cards* mint no
        case, because nobody observed them against code.
        """

        artifact_id = require_id(payload.get("artifact_id"), "findings_observed.artifact_id")
        artifact = self._artifact(artifact_id)
        if artifact["artifact_type"] not in CASE_OPENING_ARTIFACT_TYPES:
            raise _error(f"ARTIFACT_TYPE_CANNOT_OPEN_CASES:{artifact['artifact_type']}")
        run_id = require_id(payload.get("run_id"), "findings_observed.run_id")
        if artifact.get("run_id") != run_id:
            raise _error("FINDINGS_OBSERVED_ARTIFACT_RUN_MISMATCH")
        run = self._run(run_id)
        if run["run_type"] not in OBSERVING_RUN_TYPES:
            raise _error("FINDINGS_OBSERVED_REQUIRES_OBSERVING_RUN")
        digest = validate_digest(payload.get("artifact_digest"), "findings_observed.artifact_digest")
        if artifact["content_digest"] != digest:
            raise _error("FINDINGS_OBSERVED_ARTIFACT_DIGEST_MISMATCH")
        ref_set = validate_ref_set(payload.get("ref_set"), "findings_observed.ref_set")
        self._require_registered_ref_set(ref_set, "findings_observed.ref_set")
        self._require_scope_for_ref_set(ref_set, "findings_observed.ref_set")
        if not ref_sets_equal(artifact["ref_set"], ref_set):
            raise _error("FINDINGS_OBSERVED_REF_MISMATCH")
        self._apply_case_operations(payload.get("case_operations", []), artifact_id=artifact_id, run_id=run_id)

    def _apply_review_merged(self, payload: dict[str, Any]) -> None:
        """Materialize an immutable merge presentation without changing cases.

        A merge is a review of already-recorded review evidence, not a fresh
        observation.  Its rows therefore point back to exact source
        observations and retain every source row.  In particular, this handler
        intentionally does *not* call ``_apply_observation`` or a case mutation
        helper: grouping two findings in Markdown must never silently merge,
        relate, reopen, or resolve their canonical cases.
        """

        run_payload = payload.get("run")
        artifact_payload = payload.get("artifact")
        raw_receipts = payload.get("source_receipts")
        raw_rows = payload.get("presentation_rows")
        if not isinstance(run_payload, dict) or not isinstance(artifact_payload, dict):
            raise _error("INVALID_MERGED_REVIEW_INGRESS")
        if not isinstance(raw_receipts, list) or len(raw_receipts) < 2:
            raise _error("MISSING_REF:merged_review.source_receipts")
        if not isinstance(raw_rows, list):
            raise _error("INVALID_MERGED_REVIEW_PRESENTATION_ROWS")

        run_id = require_id(run_payload.get("run_id"), "merged_review.run_id")
        if run_payload.get("run_type") != "merge":
            raise _error("MERGED_REVIEW_RUN_TYPE_MISMATCH")
        merge_ref_set = validate_ref_set(run_payload.get("ref_set"), "merged_review.run.ref_set")
        if not ref_set_matches_current(merge_ref_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:merged_review")
        raw_input_ids = run_payload.get("input_artifact_ids")
        if not isinstance(raw_input_ids, list):
            raise _error("MISSING_REF:merged_review.run.input_artifact_ids")
        input_ids = tuple(sorted({require_id(item, "merged_review.run.input_artifact_ids") for item in raw_input_ids}))
        if len(input_ids) != len(raw_input_ids):
            raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")

        receipts: dict[str, dict[str, Any]] = {}
        for raw in raw_receipts:
            if not isinstance(raw, dict):
                raise _error("INVALID_MERGED_REVIEW_SOURCE_RECEIPT")
            source_artifact_id = require_id(raw.get("artifact_id"), "merged_review.source_receipt.artifact_id")
            if source_artifact_id in receipts:
                raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")
            source_artifact = self._artifact(source_artifact_id)
            if source_artifact["artifact_type"] != "review":
                raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_TYPE_MISMATCH")
            source_digest = validate_digest(raw.get("content_digest"), "merged_review.source_receipt.content_digest")
            if source_digest != source_artifact["content_digest"]:
                raise _error("MERGED_REVIEW_SOURCE_DIGEST_MISMATCH")
            source_run_id = require_id(raw.get("run_id"), "merged_review.source_receipt.run_id")
            if source_run_id != source_artifact.get("run_id"):
                raise _error("MERGED_REVIEW_SOURCE_RUN_MISMATCH")
            source_run = self._run(source_run_id)
            if source_run["run_type"] != "review":
                raise _error("MERGED_REVIEW_SOURCE_RUN_TYPE_MISMATCH")
            source_ref_set = validate_ref_set(raw.get("ref_set"), "merged_review.source_receipt.ref_set")
            if not ref_sets_equal(source_ref_set, source_artifact["ref_set"]):
                raise _error("MERGED_REVIEW_SOURCE_REF_MISMATCH")
            if not ref_sets_equal(source_ref_set, source_run["ref_set"]):
                raise _error("MERGED_REVIEW_SOURCE_RUN_REF_MISMATCH")
            if not ref_sets_equal(source_ref_set, merge_ref_set):
                raise _error("MERGED_REVIEW_SOURCE_REF_MISMATCH")
            receipts[source_artifact_id] = {
                "artifact_id": source_artifact_id,
                "content_digest": source_digest,
                "run_id": source_run_id,
                "ref_set": source_ref_set,
            }
        if tuple(sorted(receipts)) != input_ids:
            raise _error("MERGED_REVIEW_INPUT_RECEIPT_MISMATCH")

        self._apply_run(run_payload)
        if artifact_payload.get("run_id") != run_id:
            raise _error("MERGED_REVIEW_ARTIFACT_RUN_MISMATCH")
        self._apply_artifact(artifact_payload, allow_merged_review=True)
        artifact_id = require_id(artifact_payload.get("artifact_id"), "merged_review.artifact_id")
        artifact = self._artifact(artifact_id)
        if artifact["artifact_type"] != "merged_review":
            raise _error("MERGED_REVIEW_ARTIFACT_TYPE_MISMATCH")
        if tuple(artifact.get("source_artifact_ids") or ()) != input_ids:
            raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_MISMATCH")

        expected_observations = {
            (source_artifact_id, observation_id)
            for source_artifact_id in input_ids
            for observation_id, observation in self.observations.items()
            if observation["artifact_id"] == source_artifact_id
        }
        seen_observations: set[tuple[str, str]] = set()
        seen_presentation_keys: set[str] = set()
        for raw_row in raw_rows:
            if not isinstance(raw_row, dict):
                raise _error("INVALID_MERGED_REVIEW_PRESENTATION_ROW")
            presentation_key = require_string(
                raw_row.get("presentation_key"), "merged_review.presentation_key"
            )
            if presentation_key in seen_presentation_keys:
                raise _error("DUPLICATE_MERGED_REVIEW_PRESENTATION_KEY")
            seen_presentation_keys.add(presentation_key)
            raw_observations = raw_row.get("source_observations")
            if not isinstance(raw_observations, list) or not raw_observations:
                raise _error("MISSING_REF:merged_review.source_observations")
            source_observations: list[dict[str, str]] = []
            case_ids: set[str] = set()
            for raw_observation in raw_observations:
                if not isinstance(raw_observation, dict):
                    raise _error("INVALID_MERGED_REVIEW_SOURCE_OBSERVATION")
                source_artifact_id = require_id(
                    raw_observation.get("source_artifact_id"),
                    "merged_review.source_observation.source_artifact_id",
                )
                if source_artifact_id not in receipts:
                    raise _error("MERGED_REVIEW_SOURCE_OBSERVATION_OUTSIDE_SOURCE_SET")
                observation_id = require_id(
                    raw_observation.get("observation_id"),
                    "merged_review.source_observation.observation_id",
                )
                case_id = require_id(raw_observation.get("case_id"), "merged_review.source_observation.case_id")
                observation = self.observations.get(observation_id)
                if observation is None:
                    raise _error(f"MISSING_REF:observation:{observation_id}")
                if observation["artifact_id"] != source_artifact_id or observation["case_id"] != case_id:
                    raise _error("MERGED_REVIEW_SOURCE_OBSERVATION_MISMATCH")
                source_key = (source_artifact_id, observation_id)
                if source_key in seen_observations:
                    raise _error("DUPLICATE_MERGED_REVIEW_SOURCE_OBSERVATION")
                seen_observations.add(source_key)
                case_ids.add(case_id)
                source_observations.append(
                    {
                        "source_artifact_id": source_artifact_id,
                        "case_id": case_id,
                        "observation_id": observation_id,
                    }
                )
            self.merge_projections[(artifact_id, presentation_key)] = {
                "case_ids": tuple(sorted(case_ids)),
                "source_observations": tuple(
                    sorted(source_observations, key=lambda item: (item["source_artifact_id"], item["observation_id"]))
                ),
            }
        if seen_observations != expected_observations:
            raise _error("MERGED_REVIEW_SOURCE_OBSERVATION_COVERAGE_MISMATCH")

    def _apply_case_opened(self, payload: dict[str, Any]) -> None:
        case_id = require_id(payload.get("case_id"), "case_id")
        if case_id in self.cases:
            raise _error(f"DUPLICATE_ID:case:{case_id}")
        fingerprint = validate_digest(payload.get("fingerprint"), "case.fingerprint")
        title = require_string(payload.get("title"), "case.title")
        history_incomplete = payload.get("history_incomplete", False)
        if not isinstance(history_incomplete, bool):
            raise _error("INVALID_HISTORY_INCOMPLETE")
        legacy_root = payload.get("legacy_root")
        if history_incomplete and not isinstance(legacy_root, str):
            raise _error("LEGACY_ROOT_REQUIRED")
        kind = payload.get("kind", "defect")
        if kind not in CASE_KINDS:
            raise _error(f"INVALID_CASE_KIND:{kind}")
        self.cases[case_id] = {
            "fingerprint": fingerprint,
            "title": title,
            "kind": kind,
            "history_incomplete": history_incomplete,
            "legacy_root": legacy_root,
            "outcome": "open",
            "work_state": "unstarted",
            "evidence_state": "unverified",
            "integration_state": "unmerged",
            "release_state": "not-deployed",
            "observations": [],
            "attempts": [],
            "verification_records": [],
            "events": [],
        }
        self.case_edges.setdefault(case_id, set())

    def _apply_case_relation(self, payload: dict[str, Any]) -> None:
        relation = require_string(payload.get("relation"), "case.relation")
        source_id = require_id(payload.get("source_case_id"), "case.source_case_id")
        self._case(source_id)
        raw_targets = payload.get("target_case_ids")
        if not isinstance(raw_targets, list) or not raw_targets:
            raise _error("MISSING_REF:case.target_case_ids")
        target_ids = [require_id(target, "case.target_case_ids") for target in raw_targets]
        if len(set(target_ids)) != len(target_ids) or source_id in target_ids:
            raise _error("INVALID_CASE_RELATION")
        for target_id in target_ids:
            self._case(target_id)
        if relation == "split":
            if len(target_ids) < 2:
                raise _error("SPLIT_REQUIRES_TWO_TARGETS")
            self.cases[source_id]["outcome"] = "split"
        elif relation == "merged_into":
            if len(target_ids) != 1:
                raise _error("MERGE_REQUIRES_ONE_TARGET")
            self.cases[source_id]["outcome"] = "merged"
        elif relation == "duplicate_of":
            if len(target_ids) != 1:
                raise _error("DUPLICATE_REQUIRES_ONE_TARGET")
            self.cases[source_id]["outcome"] = "duplicate"
        else:
            raise _error("INVALID_CASE_RELATION")
        self.case_edges.setdefault(source_id, set()).update(target_ids)

    def _apply_observation(self, payload: dict[str, Any]) -> None:
        observation_id = require_id(payload.get("observation_id"), "observation_id")
        if observation_id in self.observations:
            raise _error(f"DUPLICATE_ID:observation:{observation_id}")
        artifact_id = require_id(payload.get("artifact_id"), "observation.artifact_id")
        artifact = self._artifact(artifact_id)
        run_id = require_id(payload.get("run_id"), "observation.run_id")
        run = self._run(run_id)
        if run["run_type"] not in OBSERVING_RUN_TYPES:
            raise _error("OBSERVATION_REQUIRES_OBSERVING_RUN")
        if artifact.get("run_id") != run_id:
            raise _error("OBSERVATION_ARTIFACT_RUN_MISMATCH")
        case_id = require_id(payload.get("case_id"), "observation.case_id")
        case = self._case(case_id)
        status = require_string(payload.get("status"), "observation.status")
        if status not in {
            "open",
            "persists",
            "regressed",
            "not_observed",
            "flaky",
            "environmental",
            "inconclusive",
        }:
            raise _error("INVALID_OBSERVATION_STATUS")
        if status in {"open", "persists", "regressed"} and case["outcome"] in {
            "duplicate",
            "merged",
            "split",
        }:
            raise _error(f"CASE_RELATION_REQUIRES_CANONICAL_TARGET:{case_id}")
        ref_set = validate_ref_set(payload.get("ref_set"), "observation.ref_set")
        self._require_registered_ref_set(ref_set, "observation.ref_set")
        self._require_scope_for_ref_set(ref_set, "observation.ref_set")
        if not ref_sets_equal(artifact["ref_set"], ref_set):
            raise _error("OBSERVATION_ARTIFACT_REF_MISMATCH")
        if not ref_sets_equal(run["ref_set"], ref_set):
            raise _error("OBSERVATION_RUN_REF_MISMATCH")
        if status in {"open", "persists", "regressed"} and not ref_set_matches_current(ref_set, self.current_refs):
            # An observation claims a defect is present in code that still
            # exists, and carry-forward — not equality with the head — is what
            # makes that claim true. The walk stops at `revert`, `rollback` and
            # `override`, so a ref whose work was removed stays refused.
            #
            # The second condition is the same question, not an exception to
            # it. Where the head moved *because this case was fixed and
            # verified*, the observation's ref predates the fix, so the claim is
            # false at the current head however faithfully the chain reaches
            # back to it. Carry-forward cannot tell that apart — the merge that
            # landed the fix carries work forward exactly like any other — but
            # the case outcome can, and stopping a historical observation from
            # reopening a verified case is precisely what the strict gate used
            # to do. Losing that would trade one silent wrong answer for
            # another.
            #
            # This applies to every route into this handler — `findings_observed`,
            # `review_ingested` and a standalone `observation_recorded` — because
            # the claim being checked is the same claim in all three.
            carried_forward = ref_set_is_current_or_carried_forward(ref_set, self.current_refs, self.head_moves)
            if not carried_forward or case["outcome"] in VERIFIED_OUTCOMES:
                raise StaleGraphHead("STALE_CODE_HEAD:observation")
        self.observations[observation_id] = {
            "artifact_id": artifact_id,
            "run_id": run_id,
            "case_id": case_id,
            "status": status,
            "ref_set": ref_set,
        }
        case["observations"].append(observation_id)
        if status == "regressed":
            case["outcome"] = "regressed"
            case["evidence_state"] = "failed"
        elif status in {"open", "persists"} and case["outcome"] not in {"split", "merged", "duplicate"}:
            case["outcome"] = "open"

    def _apply_attempt_started(self, payload: dict[str, Any]) -> None:
        attempt_id = require_id(payload.get("attempt_id"), "attempt_id")
        if attempt_id in self.attempts:
            raise _error(f"DUPLICATE_ID:attempt:{attempt_id}")
        guide_artifact_id = require_id(payload.get("guide_artifact_id"), "attempt.guide_artifact_id")
        guide = self._artifact(guide_artifact_id)
        if guide["artifact_type"] != "guide":
            raise _error("ATTEMPT_REQUIRES_GUIDE")
        raw_cases = payload.get("case_ids")
        if not isinstance(raw_cases, list) or not raw_cases:
            raise _error("MISSING_REF:attempt.case_ids")
        case_ids = tuple(sorted({require_id(item, "attempt.case_ids") for item in raw_cases}))
        if len(case_ids) != len(raw_cases):
            raise _error("DUPLICATE_CASE_IN_ATTEMPT")
        guide_case_ids = tuple(guide["case_ids"] or ())
        if not set(case_ids).issubset(guide_case_ids):
            raise _error("ATTEMPT_GUIDE_CASE_SCOPE_MISMATCH")
        for case_id in case_ids:
            case = self._case(case_id)
            if case["outcome"] in INACTIVE_OUTCOMES:
                raise _error(f"CASE_NOT_ACTIVE:{case_id}")
        hypothesis_id = require_id(payload.get("hypothesis_id"), "attempt.hypothesis_id")
        hypothesis_digest = validate_digest(payload.get("hypothesis_digest"), "attempt.hypothesis_digest")
        # One slot, two honest names.  The digest's job is to discriminate
        # retries — `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` below refuses a repeat
        # of a strategy that already failed — and that job is identical whether
        # the work repairs a fault or builds something new.  What differed was
        # the name: `root_cause_digest` on an attempt over a capability case
        # demanded a diagnosis of a fault that never existed, so the only way to
        # satisfy a required field was to invent one.  `approach_digest` is the
        # same slot named for what a capability attempt actually has.  The wire
        # field keeps its original spelling so every historical event stays
        # valid; nothing is rewritten to make this true.
        kinds = {self._case(case_id).get("kind", "defect") for case_id in case_ids}
        supplied = {
            name
            for name in ("root_cause_digest", "approach_digest")
            if payload.get(name) is not None
        }
        if len(supplied) > 1:
            raise _error("ATTEMPT_DIGEST_NAMED_TWICE")
        if kinds == {"capability"} and "root_cause_digest" in supplied:
            raise _error("CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE")
        if "capability" not in kinds and "approach_digest" in supplied:
            raise _error("DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE")
        root_cause_digest = validate_digest(
            payload.get("approach_digest") if "approach_digest" in supplied else payload.get("root_cause_digest"),
            "attempt.approach_digest" if kinds == {"capability"} else "attempt.root_cause_digest",
        )
        base_ref_set = validate_ref_set(payload.get("base_ref_set"), "attempt.base_ref_set")
        head_ref_set = validate_ref_set(payload.get("head_ref_set"), "attempt.head_ref_set")
        expected_head_set = validate_ref_set(payload.get("expected_head_set"), "attempt.expected_head_set")
        self._require_registered_ref_set(base_ref_set, "attempt.base_ref_set")
        self._require_registered_ref_set(head_ref_set, "attempt.head_ref_set")
        self._require_registered_ref_set(expected_head_set, "attempt.expected_head_set")
        self._require_scope_for_ref_set(expected_head_set, "attempt.expected_head_set")
        if not ref_sets_equal(head_ref_set, expected_head_set):
            raise _error("ATTEMPT_EXPECTED_HEAD_MISMATCH")
        if not ref_sets_equal(base_ref_set, expected_head_set):
            raise _error("ATTEMPT_BASE_HEAD_MISMATCH")
        if not ref_set_matches_current(expected_head_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:attempt")
        for prior in self.attempts.values():
            if (
                prior["guide_artifact_id"] == guide_artifact_id
                and set(prior["case_ids"]) & set(case_ids)
                and prior["hypothesis_digest"] == hypothesis_digest
                and prior["root_cause_digest"] == root_cause_digest
                and (
                    prior["work_state"] in {"blocked", "abandoned"}
                    or prior["evidence_state"] in {"failed", "flaky", "environmental", "inconclusive"}
                )
            ):
                raise _error("BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS")
        attempt = {
            "guide_artifact_id": guide_artifact_id,
            "case_ids": case_ids,
            "hypothesis_id": hypothesis_id,
            "hypothesis_digest": hypothesis_digest,
            "root_cause_digest": root_cause_digest,
            "base_ref_set": base_ref_set,
            "head_ref_set": head_ref_set,
            "expected_head_set": expected_head_set,
            "result_ref_set": None,
            "integrated_ref_sets": [],
            "integration_records": [],
            "progress_history": [],
            "guide_case_ids": guide_case_ids,
            "outstanding_case_ids": tuple(case_id for case_id in guide_case_ids if case_id not in case_ids),
            "work_state": "planned",
            "integration_state": "candidate",
            "evidence_state": "unverified",
            "events": [],
        }
        self.attempts[attempt_id] = attempt
        for case_id in case_ids:
            self.cases[case_id]["attempts"].append(attempt_id)
            self.cases[case_id]["work_state"] = "in_progress"

    def _apply_attempt_progressed(self, payload: dict[str, Any]) -> None:
        attempt_id = require_id(payload.get("attempt_id"), "attempt_progress.attempt_id")
        attempt = self._attempt(attempt_id)
        work_state = require_string(payload.get("work_state"), "attempt_progress.work_state")
        if work_state not in ATTEMPT_WORK_STATES - {"planned"}:
            raise _error("INVALID_WORK_STATE")
        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:attempt_progress.case_ids")
        progress_case_ids = tuple(sorted({require_id(item, "attempt_progress.case_ids") for item in raw_case_ids}))
        if len(progress_case_ids) != len(raw_case_ids):
            raise _error("DUPLICATE_CASE_IN_ATTEMPT_PROGRESS")
        if progress_case_ids != attempt["case_ids"]:
            raise _error("ATTEMPT_PROGRESS_SCOPE_MISMATCH")
        evidence_state = require_string(payload.get("evidence_state"), "attempt_progress.evidence_state")
        if evidence_state not in EVIDENCE_STATES:
            raise _error("INVALID_EVIDENCE_STATE")
        if evidence_state == "verified":
            raise _error("ATTEMPT_PROGRESS_CANNOT_VERIFY")
        permitted_evidence = {
            "in_progress": {"unverified"},
            "implemented": {"unverified"},
            "blocked": {"unverified", "failed", "flaky", "environmental", "inconclusive"},
            "abandoned": {"unverified", "failed", "flaky", "environmental", "inconclusive"},
        }
        if evidence_state not in permitted_evidence[work_state]:
            raise _error("ATTEMPT_PROGRESS_EVIDENCE_STATE_MISMATCH")
        evidence_digest = validate_digest(payload.get("evidence_digest"), "attempt_progress.evidence_digest")
        allowed_transitions = {
            "planned": {"in_progress", "implemented", "blocked", "abandoned"},
            "in_progress": {"in_progress", "implemented", "blocked", "abandoned"},
            "blocked": {"in_progress", "implemented", "abandoned"},
            "implemented": set(),
            "abandoned": set(),
        }
        if work_state not in allowed_transitions[attempt["work_state"]]:
            raise _error("INVALID_WORK_STATE_TRANSITION")
        normalized_result = validate_ref_set(payload.get("result_ref_set"), "attempt_progress.result_ref_set")
        self._require_registered_ref_set(normalized_result, "attempt_progress.result_ref_set")
        self._require_scope_for_ref_set(normalized_result, "attempt_progress.result_ref_set")
        if {revision_key(ref) for ref in normalized_result} != {
            revision_key(ref) for ref in attempt["expected_head_set"]
        }:
            raise _error("ATTEMPT_RESULT_SCOPE_MISMATCH")
        if work_state == "implemented":
            attempt["result_ref_set"] = normalized_result
        attempt["work_state"] = work_state
        attempt["evidence_state"] = evidence_state
        attempt["progress_history"].append(
            {
                "event_id": self.active_event_id,
                "case_ids": progress_case_ids,
                "work_state": work_state,
                "result_ref_set": normalized_result,
                "evidence_state": evidence_state,
                "evidence_digest": evidence_digest,
            }
        )
        for case_id in attempt["case_ids"]:
            self.cases[case_id]["work_state"] = work_state

    def _apply_integration(self, payload: dict[str, Any]) -> None:
        operation = require_string(payload.get("operation"), "integration.operation")
        valid_operations = {"merge", "cherry_pick", "rebase", "manual_hotfix", "revert", "rollback", "override"}
        if operation not in valid_operations:
            raise _error("INVALID_INTEGRATION_OPERATION")
        expected = validate_ref_set(payload.get("expected_head_set"), "integration.expected_head_set")
        result = validate_ref_set(payload.get("result_ref_set"), "integration.result_ref_set")
        self._require_registered_ref_set(expected, "integration.expected_head_set")
        self._require_registered_ref_set(result, "integration.result_ref_set")
        self._require_scope_for_ref_set(result, "integration.result_ref_set")
        if {revision_key(item) for item in expected} != {revision_key(item) for item in result}:
            raise _error("INTEGRATION_SCOPE_MISMATCH")
        if not ref_set_matches_current(expected, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:integration")
        raw_proof_run_id = payload.get("integration_proof_run_id")
        raw_proof_artifact_id = payload.get("integration_proof_artifact_id")
        if raw_proof_run_id is None:
            raise _error("MISSING_REF:integration.integration_proof_run_id")
        if raw_proof_artifact_id is None:
            raise _error("MISSING_REF:integration.integration_proof_artifact_id")
        proof_run_id = require_id(raw_proof_run_id, "integration.integration_proof_run_id")
        proof_artifact_id = require_id(raw_proof_artifact_id, "integration.integration_proof_artifact_id")
        proof_digest = validate_digest(payload.get("integration_proof_digest"), "integration.integration_proof_digest")
        proof_run = self._run(proof_run_id)
        proof_artifact = self._artifact(proof_artifact_id)
        if proof_run["run_type"] != "integration":
            raise _error("INTEGRATION_PROOF_REQUIRES_INTEGRATION_RUN")
        if proof_artifact["artifact_type"] != "integration_receipt":
            raise _error("INTEGRATION_PROOF_REQUIRES_RECEIPT_ARTIFACT")
        if proof_artifact["run_id"] != proof_run_id:
            raise _error("INTEGRATION_PROOF_ARTIFACT_RUN_MISMATCH")
        if proof_artifact["content_digest"] != proof_digest:
            raise _error("INTEGRATION_PROOF_DIGEST_MISMATCH")
        if not ref_sets_equal(proof_run["ref_set"], result) or not ref_sets_equal(proof_artifact["ref_set"], result):
            raise _error("INTEGRATION_PROOF_REF_MISMATCH")
        attempt_ids = payload.get("attempt_ids", [])
        if not isinstance(attempt_ids, list):
            raise _error("MISSING_REF:integration.attempt_ids")
        normalized_attempt_ids = [require_id(item, "integration.attempt_ids") for item in attempt_ids]
        if len(set(normalized_attempt_ids)) != len(normalized_attempt_ids):
            raise _error("DUPLICATE_ATTEMPT_ID")
        attempts = [self._attempt(item) for item in normalized_attempt_ids]
        for attempt in attempts:
            if attempt["work_state"] != "implemented" or attempt["result_ref_set"] is None:
                raise _error("INTEGRATION_REQUIRES_IMPLEMENTED_ATTEMPT")
            if not ref_sets_equal(attempt["expected_head_set"], expected):
                raise _error("INTEGRATION_ATTEMPT_HEAD_MISMATCH")
        raw_attempt_sources = payload.get("attempt_source_ref_sets", [])
        if not isinstance(raw_attempt_sources, list):
            raise _error("MISSING_REF:integration.attempt_source_ref_sets")
        source_by_attempt: dict[str, tuple[list[dict[str, Any]], str]] = {}
        for item in raw_attempt_sources:
            if not isinstance(item, dict):
                raise _error("INVALID_INTEGRATION_ATTEMPT_SOURCE")
            attempt_id = require_id(item.get("attempt_id"), "integration.attempt_source.attempt_id")
            if attempt_id in source_by_attempt:
                raise _error("DUPLICATE_ATTEMPT_ID")
            source_ref_set = validate_ref_set(
                item.get("result_ref_set"), "integration.attempt_source.result_ref_set"
            )
            self._require_registered_ref_set(source_ref_set, "integration.attempt_source.result_ref_set")
            evidence_digest = validate_digest(
                item.get("progress_evidence_digest"), "integration.attempt_source.progress_evidence_digest"
            )
            source_by_attempt[attempt_id] = (source_ref_set, evidence_digest)
        if set(source_by_attempt) != set(normalized_attempt_ids):
            raise _error("INTEGRATION_ATTEMPT_SOURCE_COVERAGE_MISMATCH")
        # `attempts` is built from `normalized_attempt_ids` by comprehension, so
        # the two are the same length by construction; `strict=True` states that
        # invariant instead of letting a future edit truncate silently.
        for attempt_id, attempt in zip(normalized_attempt_ids, attempts, strict=True):
            source_ref_set, source_evidence_digest = source_by_attempt[attempt_id]
            if not ref_sets_equal(source_ref_set, attempt["result_ref_set"]):
                raise _error("INTEGRATION_ATTEMPT_SOURCE_MISMATCH")
            if not attempt["progress_history"]:
                raise _error("MISSING_REF:attempt_progress_evidence")
            latest_progress = attempt["progress_history"][-1]
            if latest_progress["work_state"] != "implemented" or latest_progress["evidence_digest"] != source_evidence_digest:
                raise _error("INTEGRATION_ATTEMPT_EVIDENCE_MISMATCH")
        case_ids = payload.get("case_ids", [])
        if not isinstance(case_ids, list):
            raise _error("MISSING_REF:integration.case_ids")
        # An integration that carries attempts is a repair and must say what it
        # repaired.  An attemptless one is a movement record: it states only
        # that code arrived, so requiring a case here would force it to name a
        # case it did not fix — the misattribution `## CAS, worktrees, and
        # manual changes` warns against.  Empty is legal exactly when nothing
        # was repaired.
        if not case_ids and normalized_attempt_ids:
            raise _error("MISSING_REF:integration.case_ids")
        normalized_cases = [require_id(item, "integration.case_ids") for item in case_ids]
        if len(set(normalized_cases)) != len(normalized_cases):
            raise _error("DUPLICATE_CASE_IN_INTEGRATION")
        for case_id in normalized_cases:
            self._case(case_id)
        attempt_cases = {case_id for attempt in attempts for case_id in attempt["case_ids"]}
        if attempts and set(normalized_cases) != attempt_cases:
            raise _error("INTEGRATION_CASE_SCOPE_MISMATCH")
        if operation in {"manual_hotfix", "cherry_pick", "rebase", "revert", "rollback", "override"}:
            require_string(payload.get("reason"), "integration.reason")
        state = {
            "merge": "merged",
            "cherry_pick": "cherry-picked",
            "rebase": "rebased",
            "manual_hotfix": "manual-hotfix",
            "revert": "reverted",
            "rollback": "rolled-back",
            "override": "overridden",
        }[operation]
        for ref in result:
            self.current_refs[revision_key(ref)] = ref
        self.head_moves.append({"operation": operation, "from": expected, "to": result})
        for attempt in attempts:
            attempt["integration_state"] = state
            attempt["integrated_ref_sets"].append(result)
            attempt["integration_records"].append(
                {
                    "event_id": self.active_event_id,
                    "operation": operation,
                    "result_ref_set": result,
                    "proof_run_id": proof_run_id,
                    "proof_artifact_id": proof_artifact_id,
                    "proof_digest": proof_digest,
                }
            )
        affected_cases = set(normalized_cases)
        for attempt in attempts:
            affected_cases.update(attempt["case_ids"])
        for case_id in affected_cases:
            self.cases[case_id]["integration_state"] = state
            if operation in {"revert", "rollback"}:
                self.cases[case_id]["outcome"] = "reverted"

    def _apply_reconciliation(self, payload: dict[str, Any]) -> None:
        result = validate_ref_set(payload.get("result_ref_set"), "reconciliation.result_ref_set")
        self._require_registered_ref_set(result, "reconciliation.result_ref_set")
        self._require_scope_for_ref_set(result, "reconciliation.result_ref_set")
        require_string(payload.get("reason"), "reconciliation.reason")
        mode = payload.get("mode", "parallel")
        if mode == "parallel":
            parallel_ref_sets = payload.get("parallel_head_sets")
            if not isinstance(parallel_ref_sets, list) or len(parallel_ref_sets) < 2:
                raise _error("RECONCILIATION_REQUIRES_PARALLEL_HEADS")
            decoded = [validate_ref_set(item, "reconciliation.parallel_head_sets") for item in parallel_ref_sets]
            for ref_set in decoded:
                self._require_registered_ref_set(ref_set, "reconciliation.parallel_head_sets")
            declared_keys = set().union(*({revision_key(ref) for ref in item} for item in decoded))
            if {revision_key(ref) for ref in result} != declared_keys:
                raise _error("RECONCILIATION_SCOPE_MISMATCH")
            if len(self.active_parent_ref_snapshots) < 2:
                raise _error("RECONCILIATION_REQUIRES_PARALLEL_EVENT_HEADS")
            parent_signatures = {
                ref_snapshot_signature(snapshot) for snapshot in self.active_parent_ref_snapshots
            }
            declared_signatures = {revision_signature(ref_set) for ref_set in decoded}
            if declared_signatures != parent_signatures:
                raise _error("RECONCILIATION_PARENT_HEAD_MISMATCH")
        elif mode == "single_head_recovery":
            self._validate_single_head_recovery(payload, result)
        else:
            raise _error("INVALID_RECONCILIATION_MODE")
        self._apply_reconciliation_state_resolutions(payload)
        for ref in result:
            self.current_refs[revision_key(ref)] = ref

    def _validate_single_head_recovery(self, payload: dict[str, Any], result: list[dict[str, Any]]) -> None:
        """Validate a repair receipt after only one formerly competing head survives.

        We cannot reconstruct a missing event by guessing it, and we never
        mutate the surviving event.  Instead the recovery event remains a
        normal CAS append over the one observable parent and carries immutable
        provenance for the lost head(s).  The result ref is deliberately
        required to equal the surviving snapshot, so recovery cannot be used
        as a disguised integration or state rewrite.
        """

        if len(self.active_parent_ref_snapshots) != 1 or len(self.active_parent_event_ids) != 1:
            raise _error("SINGLE_HEAD_RECOVERY_REQUIRES_ONE_PARENT")
        parent_id = self.active_parent_event_ids[0]
        parent_snapshot = self.active_parent_ref_snapshots[0]
        if not ref_sets_equal(result, list(parent_snapshot.values())):
            raise _error("SINGLE_HEAD_RECOVERY_RESULT_MISMATCH")
        recovery_provenance = payload.get("recovery_provenance")
        if not isinstance(recovery_provenance, list) or len(recovery_provenance) < 2:
            raise _error("SINGLE_HEAD_RECOVERY_PROVENANCE_REQUIRED")
        seen: set[str] = set()
        surviving = 0
        unavailable = 0
        for item in recovery_provenance:
            if not isinstance(item, dict):
                raise _error("INVALID_SINGLE_HEAD_RECOVERY_PROVENANCE")
            event_id = require_id(item.get("event_id"), "single_head_recovery.event_id")
            if event_id in seen:
                raise _error("DUPLICATE_SINGLE_HEAD_RECOVERY_EVENT")
            seen.add(event_id)
            event_digest = validate_digest(item.get("event_digest"), "single_head_recovery.event_digest")
            ref_set = validate_ref_set(item.get("ref_set"), "single_head_recovery.ref_set")
            self._require_registered_ref_set(ref_set, "single_head_recovery.ref_set")
            availability = require_string(item.get("availability"), "single_head_recovery.availability")
            if availability == "surviving":
                surviving += 1
                if event_id != parent_id:
                    raise _error("SINGLE_HEAD_RECOVERY_PARENT_MISMATCH")
                parent_event = self.events.get(parent_id)
                if parent_event is None or parent_event["event_digest"] != event_digest:
                    raise _error("SINGLE_HEAD_RECOVERY_PARENT_DIGEST_MISMATCH")
                if not ref_sets_equal(ref_set, list(parent_snapshot.values())):
                    raise _error("SINGLE_HEAD_RECOVERY_PARENT_REF_MISMATCH")
            elif availability == "unavailable":
                unavailable += 1
                if event_id == parent_id:
                    raise _error("SINGLE_HEAD_RECOVERY_LOST_PARENT_MISMATCH")
                # A locally available event must agree with the supplied
                # digest/ref set; an absent one remains explicit provenance,
                # not a fabricated replacement event.
                known = self.events.get(event_id)
                if known is not None and known["event_digest"] != event_digest:
                    raise _error("SINGLE_HEAD_RECOVERY_PROVENANCE_DIGEST_MISMATCH")
            else:
                raise _error("INVALID_SINGLE_HEAD_RECOVERY_AVAILABILITY")
        if surviving != 1 or unavailable < 1:
            raise _error("SINGLE_HEAD_RECOVERY_PROVENANCE_INCOMPLETE")
        validate_digest(payload.get("recovery_proof_digest"), "single_head_recovery.recovery_proof_digest")

    def _apply_reconciliation_state_resolutions(self, payload: dict[str, Any]) -> None:
        """Require an explicit choice before a semantic branch conflict clears."""

        raw_case_resolutions = payload.get("case_resolutions", [])
        raw_attempt_resolutions = payload.get("attempt_resolutions", [])
        if not isinstance(raw_case_resolutions, list) or not isinstance(raw_attempt_resolutions, list):
            raise _error("INVALID_RECONCILIATION_RESOLUTIONS")
        case_resolutions: dict[str, dict[str, Any]] = {}
        for item in raw_case_resolutions:
            if not isinstance(item, dict):
                raise _error("INVALID_RECONCILIATION_CASE_RESOLUTION")
            case_id = require_id(item.get("case_id"), "reconciliation.case_resolution.case_id")
            self._case(case_id)
            states = item.get("states")
            if not isinstance(states, dict) or not states:
                raise _error("INVALID_RECONCILIATION_CASE_RESOLUTION")
            if case_id in case_resolutions:
                raise _error("DUPLICATE_RECONCILIATION_CASE_RESOLUTION")
            case_resolutions[case_id] = states
        attempt_resolutions: dict[str, dict[str, Any]] = {}
        for item in raw_attempt_resolutions:
            if not isinstance(item, dict):
                raise _error("INVALID_RECONCILIATION_ATTEMPT_RESOLUTION")
            attempt_id = require_id(item.get("attempt_id"), "reconciliation.attempt_resolution.attempt_id")
            self._attempt(attempt_id)
            states = item.get("states")
            if not isinstance(states, dict) or not states:
                raise _error("INVALID_RECONCILIATION_ATTEMPT_RESOLUTION")
            if attempt_id in attempt_resolutions:
                raise _error("DUPLICATE_RECONCILIATION_ATTEMPT_RESOLUTION")
            attempt_resolutions[attempt_id] = states

        unresolved: list[str] = []
        for conflict in self.errors:
            parts = conflict.split(":")
            if len(parts) != 3:
                unresolved.append(conflict)
                continue
            kind, subject_id, field = parts
            if kind == "PARALLEL_CASE_STATE_CONFLICT":
                states = case_resolutions.get(subject_id, {})
                value = states.get(field)
                options = self.state_conflict_options.get(f"case:{subject_id}:{field}", set())
                if not isinstance(value, str) or value not in options:
                    unresolved.append(conflict)
                    continue
                self.cases[subject_id][field] = value
                self.state_conflict_options.pop(f"case:{subject_id}:{field}", None)
            elif kind == "PARALLEL_ATTEMPT_STATE_CONFLICT":
                states = attempt_resolutions.get(subject_id, {})
                value = states.get(field)
                options = self.state_conflict_options.get(f"attempt:{subject_id}:{field}", set())
                if not isinstance(value, str) or value not in options:
                    unresolved.append(conflict)
                    continue
                self.attempts[subject_id][field] = value
                self.state_conflict_options.pop(f"attempt:{subject_id}:{field}", None)
            else:
                unresolved.append(conflict)
        self.errors = unresolved

    def _apply_verification(self, payload: dict[str, Any]) -> None:
        verify_artifact_id = require_id(payload.get("verify_artifact_id"), "verify_artifact_id")
        verify_artifact = self._artifact(verify_artifact_id)
        if verify_artifact["artifact_type"] != "verification_report":
            raise _error("VERIFY_REQUIRES_VERIFICATION_ARTIFACT")
        if not verify_artifact.get("run_id"):
            raise _error("VERIFY_ARTIFACT_REQUIRES_RUN")
        verification_run_id = require_id(payload.get("verification_run_id"), "verification_run_id")
        if verify_artifact["run_id"] != verification_run_id:
            raise _error("VERIFY_ARTIFACT_RUN_MISMATCH")
        verify_run = self._run(verification_run_id)
        if verify_run["run_type"] != "verification":
            raise _error("VERIFY_ARTIFACT_REQUIRES_VERIFICATION_RUN")
        guide_artifact_id = require_id(payload.get("guide_artifact_id"), "verify.guide_artifact_id")
        guide = self._artifact(guide_artifact_id)
        if guide["artifact_type"] != "guide":
            raise _error("VERIFY_REQUIRES_GUIDE")
        raw_attempt_ids = payload.get("attempt_ids")
        if not isinstance(raw_attempt_ids, list) or not raw_attempt_ids:
            raise _error("MISSING_REF:verify.attempt_ids")
        normalized_attempt_ids = [require_id(item, "verify.attempt_ids") for item in raw_attempt_ids]
        if len(set(normalized_attempt_ids)) != len(normalized_attempt_ids):
            raise _error("DUPLICATE_ATTEMPT_ID")
        attempts = [self._attempt(item) for item in normalized_attempt_ids]
        for attempt in attempts:
            if attempt["guide_artifact_id"] != guide_artifact_id:
                raise _error("VERIFY_GUIDE_ATTEMPT_MISMATCH")
            if attempt["work_state"] != "implemented":
                raise _error("VERIFY_REQUIRES_IMPLEMENTED_ATTEMPT")
        verified_ref_set = validate_ref_set(payload.get("verified_ref_set"), "verify.verified_ref_set")
        self._require_registered_ref_set(verified_ref_set, "verify.verified_ref_set")
        self._require_scope_for_ref_set(verified_ref_set, "verify.verified_ref_set")
        if not ref_sets_equal(verify_artifact["ref_set"], verified_ref_set):
            raise _error("VERIFY_ARTIFACT_REF_MISMATCH")
        if not ref_sets_equal(verify_run["ref_set"], verified_ref_set):
            raise _error("VERIFY_RUN_REF_MISMATCH")
        if not ref_set_matches_current(verified_ref_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:verify")
        carried_heads = heads_carried_into(self.head_moves, verified_ref_set)
        for attempt in attempts:
            exact_attempt_ref = attempt["result_ref_set"]
            direct_progress = (
                attempt["progress_history"][-1]
                if attempt["progress_history"]
                else None
            )
            exact_candidate = (
                exact_attempt_ref is not None
                and ref_sets_equal(exact_attempt_ref, verified_ref_set)
                and direct_progress is not None
                and direct_progress["work_state"] == "implemented"
                and ref_sets_equal(direct_progress["result_ref_set"], verified_ref_set)
            )
            integrated_candidate = any(
                any(ref_sets_equal(record["result_ref_set"], state) for state in carried_heads)
                and record["proof_run_id"] in self.runs
                and record["proof_artifact_id"] in self.artifacts
                for record in attempt["integration_records"]
            )
            if not exact_candidate and not integrated_candidate:
                raise _error("VERIFY_REF_ATTEMPT_MISMATCH")
        outcome = require_string(payload.get("outcome"), "verify.outcome")
        if outcome not in VERIFY_OUTCOMES:
            raise _error("INVALID_VERIFICATION_OUTCOME")
        emitted_by = require_string(payload.get("emitted_by"), "verify.emitted_by")
        raw_results = payload.get("case_results")
        if not isinstance(raw_results, list) or not raw_results:
            raise _error("MISSING_REF:verify.case_results")
        expected_case_ids = {case_id for attempt in attempts for case_id in attempt["case_ids"]}
        result_ids: set[str] = set()
        results: list[tuple[str, str]] = []
        for item in raw_results:
            if not isinstance(item, dict):
                raise _error("INVALID_VERIFY_CASE_RESULT")
            case_id = require_id(item.get("case_id"), "verify.case_result.case_id")
            self._case(case_id)
            result = require_string(item.get("result"), "verify.case_result.result")
            if result not in {"resolved", "unresolved", "flaky", "environmental", "inconclusive"}:
                raise _error("INVALID_VERIFY_CASE_RESULT")
            result_ids.add(case_id)
            results.append((case_id, result))
        if len(result_ids) != len(results):
            raise _error("DUPLICATE_VERIFY_CASE_RESULT")
        if result_ids != expected_case_ids:
            raise _error("VERIFY_CASE_COVERAGE_MISMATCH")
        result_values = {result for _, result in results}
        if result_values == {"resolved"}:
            expected_outcome = "passed"
        elif "resolved" in result_values:
            expected_outcome = "partial"
        elif result_values == {"unresolved"}:
            expected_outcome = "failed"
        elif len(result_values) == 1:
            expected_outcome = next(iter(result_values))
        else:
            expected_outcome = "inconclusive"
        if outcome != expected_outcome:
            raise _error("VERIFY_OUTCOME_CASE_RESULT_MISMATCH")
        if any(result == "resolved" for _, result in results) and emitted_by != "impl-verify":
            raise _error("VERIFIED_RESOLVED_REQUIRES_IMPL_VERIFY")
        legacy_reconciled = payload.get("legacy_reconciled", False)
        if not isinstance(legacy_reconciled, bool):
            raise _error("INVALID_LEGACY_RECONCILED")
        observation_statuses = {
            case_id: [
                observation["status"]
                for observation in self.observations.values()
                if observation["artifact_id"] == verify_artifact_id
                and observation["run_id"] == verify_artifact["run_id"]
                and observation["case_id"] == case_id
                and ref_sets_equal(observation["ref_set"], verified_ref_set)
            ]
            for case_id, _ in results
        }
        for case_id, result in results:
            expected_observation = {"resolved": "not_observed", "unresolved": "persists"}.get(result, result)
            if observation_statuses[case_id] != [expected_observation]:
                raise _error("VERIFY_OBSERVATION_COVERAGE_MISMATCH")
        for attempt in attempts:
            attempt["evidence_state"] = {
                "passed": "verified",
                "partial": "failed",
                "failed": "failed",
                "flaky": "flaky",
                "environmental": "environmental",
                "inconclusive": "inconclusive",
            }[outcome]
        for case_id, result in results:
            case = self.cases[case_id]
            if result == "resolved":
                if outcome not in {"passed", "partial"}:
                    raise _error("RESOLUTION_REQUIRES_PASSED_VERIFY")
                if case["history_incomplete"] and not legacy_reconciled:
                    raise _error("LEGACY_CASE_REQUIRES_RECONCILIATION")
                case["outcome"] = VERIFIED_OUTCOME_BY_KIND[case.get("kind", "defect")]
                case["evidence_state"] = "verified"
            else:
                case["outcome"] = "open"
                case["evidence_state"] = {
                    "unresolved": "failed",
                    "flaky": "flaky",
                    "environmental": "environmental",
                    "inconclusive": "inconclusive",
                }[result]
            case["verification_records"].append(
                {
                    "event_id": self.active_event_id,
                    "verification_run_id": verification_run_id,
                    "verify_artifact_id": verify_artifact_id,
                    "guide_artifact_id": guide_artifact_id,
                    "attempt_ids": tuple(normalized_attempt_ids),
                    "verified_ref_set": verified_ref_set,
                    "outcome": outcome,
                    "case_result": result,
                }
            )

    def _apply_case_outcome(self, payload: dict[str, Any]) -> None:
        outcome = require_string(payload.get("outcome"), "case_outcome.outcome")
        if outcome not in {"accepted-risk", "deferred"}:
            raise _error("INVALID_CASE_OUTCOME")
        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:case_outcome.case_ids")
        if outcome in {"accepted-risk", "deferred"}:
            require_string(payload.get("reason"), "case_outcome.reason")
            review_after = require_string(payload.get("review_after"), "case_outcome.review_after")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_after):
                raise _error("INVALID_REVIEW_AFTER")
        for item in raw_case_ids:
            case = self._case(item)
            case["outcome"] = outcome

    def _apply_release(self, payload: dict[str, Any]) -> None:
        release_state = require_string(payload.get("release_state"), "release.release_state")
        if release_state not in {"deployed", "live-verified"}:
            raise _error("INVALID_RELEASE_STATE")
        ref_set = validate_ref_set(payload.get("ref_set"), "release.ref_set")
        self._require_registered_ref_set(ref_set, "release.ref_set")
        self._require_scope_for_ref_set(ref_set, "release.ref_set")
        if not ref_set_matches_current(ref_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:release")
        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:release.case_ids")
        if release_state == "live-verified":
            require_string(payload.get("live_evidence"), "release.live_evidence")
        for item in raw_case_ids:
            case = self._case(item)
            if release_state == "live-verified" and case["release_state"] != "deployed":
                raise _error("LIVE_VERIFICATION_REQUIRES_DEPLOYMENT")
            case["release_state"] = release_state


def _validate_project(value: Any) -> dict[str, str]:
    if not isinstance(value, dict):
        raise _error("MISSING_REF:project")
    project_id = require_id(value.get("project_id"), "project.project_id")
    project_key = require_string(value.get("project_key"), "project.project_key")
    reject_dynamic(project_key, "project.project_key")
    normalized = {"project_id": project_id, "project_key": project_key}
    initiative_id = value.get("initiative_id")
    if initiative_id is not None:
        normalized["initiative_id"] = require_id(initiative_id, "project.initiative_id")
    return normalized


def _validate_scope(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise _error("MISSING_REF:scope")
    normalized: list[dict[str, str]] = []
    for index, raw in enumerate(value):
        if not isinstance(raw, dict):
            raise _error("MISSING_REF:scope")
        repo_id = require_id(raw.get("repo_id"), f"scope[{index}].repo_id")
        component = require_string(raw.get("component"), f"scope[{index}].component")
        if component in {".", ".."} or component.startswith(("/", "./")) or any(part in {"", ".", ".."} for part in component.split("/")):
            raise _error(f"INVALID_COMPONENT:scope[{index}].component")
        normalized.append({"repo_id": repo_id, "component": component})
    if len({(item["repo_id"], item["component"]) for item in normalized}) != len(normalized):
        raise _error("DUPLICATE_SCOPE")
    return sorted(normalized, key=lambda item: (item["repo_id"], item["component"]))


def validate_envelope(raw: Any, *, verify_digest: bool = True) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise _error("INVALID_EVENT")
    schema = raw.get("schema")
    if schema != SCHEMA:
        raise _error("INVALID_SCHEMA")
    event_id = require_id(raw.get("event_id"), "event_id")
    event_type = require_string(raw.get("event_type"), "event_type")
    recorded_at = require_string(raw.get("recorded_at"), "recorded_at")
    if not RFC3339_PATTERN.fullmatch(recorded_at):
        raise _error("INVALID_RECORDED_AT")
    parents = raw.get("parents")
    if not isinstance(parents, list):
        raise _error("INVALID_PARENTS")
    normalized_parents = [require_id(parent, "parent") for parent in parents]
    if len(set(normalized_parents)) != len(normalized_parents):
        raise _error("INVALID_PARENTS")
    expected = raw.get("expected_graph_heads", normalized_parents)
    if not isinstance(expected, list):
        raise _error("INVALID_EXPECTED_HEADS")
    normalized_expected = [require_id(parent, "expected_graph_heads") for parent in expected]
    if tuple(sorted(normalized_parents)) != tuple(sorted(normalized_expected)):
        raise _error("CAS_PARENT_MISMATCH")
    payload = raw.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    normalized = {
        "schema": SCHEMA,
        "event_id": event_id,
        "event_type": event_type,
        "recorded_at": recorded_at,
        "parents": sorted(normalized_parents),
        "expected_graph_heads": sorted(normalized_expected),
        "project": _validate_project(raw.get("project")),
        "scope": _validate_scope(raw.get("scope", [])),
        "payload": copy.deepcopy(payload),
    }
    digest = raw.get("event_digest")
    if verify_digest:
        expected_digest = sha256(normalized)
        if digest != expected_digest:
            raise _error("EVENT_DIGEST_MISMATCH")
        normalized["event_digest"] = expected_digest
    elif digest is not None:
        normalized["event_digest"] = require_immutable_ref(digest, "event_digest", kind="content")
    return normalized


def seal_event(event: dict[str, Any], parents: Iterable[str]) -> dict[str, Any]:
    raw = copy.deepcopy(event)
    normalized_parents = list(normalize_heads(parents))
    if normalized_parents == [GENESIS]:
        normalized_parents = []
    raw["schema"] = SCHEMA
    raw.setdefault("recorded_at", utc_now())
    raw["parents"] = normalized_parents
    raw["expected_graph_heads"] = normalized_parents
    normalized = validate_envelope(
        {**raw, "event_digest": "sha256:" + "0" * 64}, verify_digest=False
    )
    normalized["event_digest"] = sha256({key: value for key, value in normalized.items() if key != "event_digest"})
    return normalized


def _topological_order(events: dict[str, dict[str, Any]]) -> tuple[list[str], tuple[str, ...]]:
    children: dict[str, set[str]] = {event_id: set() for event_id in events}
    in_degree: dict[str, int] = dict.fromkeys(events, 0)
    for event_id, event in events.items():
        for parent in event["parents"]:
            if parent not in events:
                raise _error(f"MISSING_REF:event_parent:{parent}")
            children[parent].add(event_id)
            in_degree[event_id] += 1
    ready = sorted(event_id for event_id, degree in in_degree.items() if degree == 0)
    order: list[str] = []
    while ready:
        current = ready.pop(0)
        order.append(current)
        for child in sorted(children[current]):
            in_degree[child] -= 1
            if in_degree[child] == 0:
                ready.append(child)
                ready.sort()
    if len(order) != len(events):
        raise _error("GRAPH_CYCLE:event")
    heads = tuple(sorted(event_id for event_id, values in children.items() if not values))
    return order, heads


def _assert_acyclic(edges: dict[str, set[str]], label: str) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            raise _error(f"GRAPH_CYCLE:{label}")
        if node in visited:
            return
        visiting.add(node)
        for target in edges.get(node, set()):
            visit(target)
        visiting.remove(node)
        visited.add(node)

    for node in sorted(edges):
        visit(node)


def _clone_projection(source: Graph, *, events: dict[str, dict[str, Any]], order: list[str], heads: tuple[str, ...]) -> Graph:
    """Clone materialized state without treating sibling events as ancestors."""

    return Graph(
        events=events,
        topological_order=order,
        heads=heads,
        project=copy.deepcopy(source.project),
        repositories=copy.deepcopy(source.repositories),
        runs=copy.deepcopy(source.runs),
        artifacts=copy.deepcopy(source.artifacts),
        cases=copy.deepcopy(source.cases),
        observations=copy.deepcopy(source.observations),
        review_projections=copy.deepcopy(source.review_projections),
        merge_projections=copy.deepcopy(source.merge_projections),
        attempts=copy.deepcopy(source.attempts),
        current_refs=copy.deepcopy(source.current_refs),
        event_ref_snapshots=copy.deepcopy(source.event_ref_snapshots),
        active_parent_ref_snapshots=copy.deepcopy(source.active_parent_ref_snapshots),
        active_parent_event_ids=tuple(source.active_parent_event_ids),
        active_event_id=source.active_event_id,
        case_edges=copy.deepcopy(source.case_edges),
        artifact_edges=copy.deepcopy(source.artifact_edges),
        errors=list(source.errors),
        state_conflict_options=copy.deepcopy(source.state_conflict_options),
        project_registered=source.project_registered,
        root_bootstrap=copy.deepcopy(source.root_bootstrap),
        head_moves=copy.deepcopy(source.head_moves),
    )


# Entity dicts are keyed by a plain id (runs, artifacts, observations) or by a
# ``(artifact_id, producer_key)`` pair (the two projection maps). This merge only
# ever compares and copies whole records, so it is genuinely generic over the
# key; naming it ``str`` claimed something the projection callers disprove.
def _merge_unique_records[RecordKey](
    target: dict[RecordKey, dict[str, Any]], incoming: dict[RecordKey, dict[str, Any]], label: str
) -> None:
    for record_id, record in incoming.items():
        existing = target.get(record_id)
        if existing is None:
            target[record_id] = copy.deepcopy(record)
        elif existing != record:
            raise _error(f"PARALLEL_ENTITY_CONFLICT:{label}:{record_id}")


def _merge_case_state(target: Graph, incoming: Graph) -> None:
    for case_id, incoming_case in incoming.cases.items():
        existing = target.cases.get(case_id)
        if existing is None:
            target.cases[case_id] = copy.deepcopy(incoming_case)
            continue
        immutable_fields = {"fingerprint", "title", "history_incomplete", "legacy_root"}
        if any(existing[field_name] != incoming_case[field_name] for field_name in immutable_fields):
            raise _error(f"PARALLEL_ENTITY_CONFLICT:case:{case_id}")
        for field_name in ("observations", "attempts"):
            existing[field_name] = list(dict.fromkeys([*existing[field_name], *incoming_case[field_name]]))
        known_verifications = {canonical_json(record) for record in existing["verification_records"]}
        for record in incoming_case["verification_records"]:
            if canonical_json(record) not in known_verifications:
                existing["verification_records"].append(copy.deepcopy(record))
                known_verifications.add(canonical_json(record))
        for field_name in ("outcome", "work_state", "evidence_state", "integration_state", "release_state"):
            if existing[field_name] != incoming_case[field_name]:
                conflict = f"PARALLEL_CASE_STATE_CONFLICT:{case_id}:{field_name}"
                if conflict not in target.errors:
                    target.errors.append(conflict)
                options = target.state_conflict_options.setdefault(
                    f"case:{case_id}:{field_name}", {existing[field_name]}
                )
                options.add(incoming_case[field_name])


def _merge_attempt_state(target: Graph, incoming: Graph) -> None:
    for attempt_id, incoming_attempt in incoming.attempts.items():
        existing = target.attempts.get(attempt_id)
        if existing is None:
            target.attempts[attempt_id] = copy.deepcopy(incoming_attempt)
            continue
        immutable_fields = {
            "guide_artifact_id",
            "case_ids",
            "guide_case_ids",
            "outstanding_case_ids",
            "hypothesis_id",
            "hypothesis_digest",
            "root_cause_digest",
            "base_ref_set",
            "head_ref_set",
            "expected_head_set",
        }
        if any(existing[field_name] != incoming_attempt[field_name] for field_name in immutable_fields):
            raise _error(f"PARALLEL_ENTITY_CONFLICT:attempt:{attempt_id}")
        if existing["result_ref_set"] != incoming_attempt["result_ref_set"]:
            raise _error(f"PARALLEL_ENTITY_CONFLICT:attempt_result:{attempt_id}")
        for field_name in ("work_state", "integration_state", "evidence_state"):
            if existing[field_name] != incoming_attempt[field_name]:
                conflict = f"PARALLEL_ATTEMPT_STATE_CONFLICT:{attempt_id}:{field_name}"
                if conflict not in target.errors:
                    target.errors.append(conflict)
                options = target.state_conflict_options.setdefault(
                    f"attempt:{attempt_id}:{field_name}", {existing[field_name]}
                )
                options.add(incoming_attempt[field_name])
        for ref_set in incoming_attempt["integrated_ref_sets"]:
            if not any(ref_sets_equal(ref_set, existing_ref_set) for existing_ref_set in existing["integrated_ref_sets"]):
                existing["integrated_ref_sets"].append(copy.deepcopy(ref_set))
        for field_name in ("integration_records", "progress_history"):
            known = {canonical_json(record) for record in existing[field_name]}
            for record in incoming_attempt[field_name]:
                if canonical_json(record) not in known:
                    existing[field_name].append(copy.deepcopy(record))
                    known.add(canonical_json(record))


def _merge_repositories(target: Graph, incoming: Graph) -> None:
    for repo_id, incoming_repo in incoming.repositories.items():
        existing = target.repositories.get(repo_id)
        if existing is None:
            target.repositories[repo_id] = copy.deepcopy(incoming_repo)
            continue
        if existing["repo_key"] != incoming_repo["repo_key"]:
            raise _error(f"PARALLEL_ENTITY_CONFLICT:repository:{repo_id}")
        by_component = {revision_key(ref): ref for ref in existing["initial_ref_set"]}
        for ref in incoming_repo["initial_ref_set"]:
            key = revision_key(ref)
            prior = by_component.get(key)
            if prior is not None and not ref_sets_equal([prior], [ref]):
                raise _error(f"PARALLEL_ENTITY_CONFLICT:repository_component:{repo_id}:{ref['component']}")
            by_component[key] = copy.deepcopy(ref)
        existing["initial_ref_set"] = sorted(by_component.values(), key=revision_key)


def _merge_parent_projections(
    parents: tuple[Graph, ...], *, events: dict[str, dict[str, Any]], order: list[str], heads: tuple[str, ...]
) -> Graph:
    """Join independent parent projections for an explicit reconciliation event."""

    if len(parents) < 2:
        raise _error("RECONCILIATION_REQUIRES_PARALLEL_EVENT_HEADS")
    merged = _clone_projection(parents[0], events=events, order=order, heads=heads)
    for parent in parents[1:]:
        if merged.project != parent.project or merged.project_registered != parent.project_registered:
            raise _error("PARALLEL_ENTITY_CONFLICT:project")
        if merged.root_bootstrap != parent.root_bootstrap:
            raise _error("PARALLEL_ENTITY_CONFLICT:root_bootstrap")
        # Both branches really did advance their own head; a reconciliation
        # joins them, so the carry-forward evidence is the union, not a winner.
        merged.head_moves.extend(
            move for move in parent.head_moves if move not in merged.head_moves
        )
        _merge_repositories(merged, parent)
        _merge_unique_records(merged.runs, parent.runs, "run")
        _merge_unique_records(merged.artifacts, parent.artifacts, "artifact")
        _merge_unique_records(merged.observations, parent.observations, "observation")
        _merge_unique_records(merged.review_projections, parent.review_projections, "review_projection")
        _merge_unique_records(merged.merge_projections, parent.merge_projections, "merge_projection")
        _merge_case_state(merged, parent)
        _merge_attempt_state(merged, parent)
        for source, targets in parent.case_edges.items():
            merged.case_edges.setdefault(source, set()).update(targets)
        for source, targets in parent.artifact_edges.items():
            merged.artifact_edges.setdefault(source, set()).update(targets)
        merged.errors.extend(error for error in parent.errors if error not in merged.errors)
        for key, options in parent.state_conflict_options.items():
            merged.state_conflict_options.setdefault(key, set()).update(options)
    # The reconciliation handler validates all parent head snapshots and writes
    # its exact result, so no branch gets to win merely by event sort order.
    merged.current_refs = {}
    return merged


def build_graph(events: Iterable[dict[str, Any]]) -> Graph:
    indexed: dict[str, dict[str, Any]] = {}
    for raw in events:
        event = validate_envelope(raw)
        event_id = event["event_id"]
        if event_id in indexed:
            raise _error(f"DUPLICATE_ID:event:{event_id}")
        indexed[event_id] = event
    if not indexed:
        raise LedgerError("LEDGER_UNAVAILABLE")
    order, heads = _topological_order(indexed)
    states: dict[str, Graph] = {}
    for event_id in order:
        event = indexed[event_id]
        parent_ids = tuple(event["parents"])
        if not parent_ids:
            graph = Graph(events=indexed, topological_order=order, heads=heads)
            parent_snapshots: tuple[dict[tuple[str, str], dict[str, Any]], ...] = ()
        else:
            parent_states = tuple(states[parent_id] for parent_id in parent_ids)
            parent_snapshots = tuple(copy.deepcopy(parent.current_refs) for parent in parent_states)
            if len(parent_states) == 1:
                graph = _clone_projection(parent_states[0], events=indexed, order=order, heads=heads)
            elif event["event_type"] == "reconciliation_recorded":
                graph = _merge_parent_projections(parent_states, events=indexed, order=order, heads=heads)
            else:
                raise _error("MULTI_PARENT_REQUIRES_RECONCILIATION")
        graph.active_parent_ref_snapshots = parent_snapshots
        graph.active_parent_event_ids = parent_ids
        graph.apply(event)
        graph.event_ref_snapshots = {
            ancestor_id: copy.deepcopy(state.current_refs) for ancestor_id, state in states.items()
        }
        graph.event_ref_snapshots[event_id] = copy.deepcopy(graph.current_refs)
        states[event_id] = graph
    if len(heads) == 1:
        graph = _clone_projection(states[heads[0]], events=indexed, order=order, heads=heads)
    else:
        # There is intentionally no synthesized projection of concurrent
        # semantic state. The event files remain visible, while resolver/lint
        # report `ambiguous` until an explicit reconciliation is appended.
        graph = _clone_projection(states[heads[0]], events=indexed, order=order, heads=heads)
        graph.errors.append("PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION")
        graph.current_refs = {}
    graph.event_ref_snapshots = {
        event_id: copy.deepcopy(state.current_refs) for event_id, state in states.items()
    }
    graph.active_parent_ref_snapshots = ()
    graph.active_parent_event_ids = ()
    graph.active_event_id = None
    _assert_acyclic(graph.case_edges, "case")
    _assert_acyclic(graph.artifact_edges, "artifact")
    return graph


def _load_event_files(directory: Path) -> list[dict[str, Any]]:
    if not directory.exists():
        raise LedgerError("LEDGER_UNAVAILABLE")
    event_files = sorted(path for path in directory.glob("*.json") if path.is_file())
    if not event_files:
        raise LedgerError("LEDGER_UNAVAILABLE")
    events: list[dict[str, Any]] = []
    for path in event_files:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise LedgerError(f"UNREADABLE_EVENT:{path.name}") from exc
        event = validate_envelope(raw)
        if not _matches_event_filename(path, event["event_digest"]):
            raise LedgerError(f"EVENT_FILENAME_DIGEST_MISMATCH:{path.name}")
        events.append(event)
    return events


def initialization_transaction_path(root: Path | str) -> Path:
    return events_path(root).parent / INITIALIZATION_TRANSACTION_FILE


def write_atomic_json(
    path: Path,
    value: dict[str, Any],
    *,
    error: str = "INITIALIZATION_JOURNAL_UNWRITABLE",
    mode: int = 0o600,
) -> None:
    """Durably replace one JSON document without ever leaving a partial file.

    ``error`` names the failure in the caller's own vocabulary so an unwritable
    target becomes a structured status rather than a traceback.  ``mode``
    defaults to owner-only, which is right for a private recovery descriptor;
    callers writing an ordinary output file pass the mode they want.
    """

    body = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    temporary = path.parent / f".{path.name}.{os.getpid()}.{hashlib.sha256(body).hexdigest()[:12]}.tmp"
    try:
        # Creating the parent belongs inside the guarded block: a target whose
        # parent is a file fails here, and that failure must be the caller's
        # structured status rather than a traceback.
        path.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        directory_descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
    except OSError as exc:
        # The target directory itself may be the thing that is unusable.
        # Cleanup failure must not replace the caller's structured error.
        with contextlib.suppress(OSError):
            temporary.unlink(missing_ok=True)
        raise LedgerError(error) from exc


def _read_initialization_transaction(root: Path | str) -> list[dict[str, Any]] | None:
    path = initialization_transaction_path(root)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LedgerError("INITIALIZATION_JOURNAL_UNREADABLE") from exc
    if not isinstance(raw, dict) or raw.get("schema") != "review-lineage/v4-initialization":
        raise LedgerError("INITIALIZATION_JOURNAL_INVALID")
    raw_events = raw.get("events")
    if not isinstance(raw_events, list) or len(raw_events) != 2:
        raise LedgerError("INITIALIZATION_JOURNAL_INVALID")
    expected_digest = sha256({"schema": raw["schema"], "events": raw_events})
    if raw.get("digest") != expected_digest:
        raise LedgerError("INITIALIZATION_JOURNAL_DIGEST_MISMATCH")
    try:
        events = [validate_envelope(event) for event in raw_events]
        if [event["event_type"] for event in events] != ["project_registered", "repository_registered"]:
            raise GraphError("INITIALIZATION_JOURNAL_INVALID")
        if events[0]["parents"] or events[1]["parents"] != [events[0]["event_id"]]:
            raise GraphError("INITIALIZATION_JOURNAL_INVALID")
        build_graph(events)
    except GraphError as exc:
        raise LedgerError(f"INITIALIZATION_JOURNAL_INVALID:{exc}") from exc
    return events


def _ledger_has_event_files(root: Path | str) -> bool:
    directory = events_path(root)
    return directory.exists() and any(path.is_file() for path in directory.glob("*.json"))


def load_graph(root: Path | str) -> Graph:
    _raise_if_legacy_bootstrap_pending(root)
    if _read_initialization_transaction(root) is not None:
        raise LedgerError("LEDGER_INITIALIZATION_RECOVERY_REQUIRED")
    return build_graph(_load_event_files(events_path(root)))


def graph_heads(root: Path | str) -> tuple[str, ...]:
    # Only an actually absent ledger is GENESIS.  Corruption, unreadable event
    # files and an interrupted initialization are unavailable states, never a
    # license to append a competing root.
    _raise_if_legacy_bootstrap_pending(root)
    if not _ledger_has_event_files(root) and _read_initialization_transaction(root) is None:
        return (GENESIS,)
    return load_graph(root).heads


def _write_event_file(directory: Path, event: dict[str, Any]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / event_filename(event["event_digest"])
    body = (json.dumps(event, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    try:
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise GraphError("EVENT_ALREADY_EXISTS") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        target.unlink(missing_ok=True)
        raise
    return target


def _acquire_local_lock(handle: Any) -> None:
    if _fcntl is not None:
        _fcntl.flock(handle.fileno(), _fcntl.LOCK_EX)
        return
    if _msvcrt is not None:  # pragma: no cover - Windows-only runtime path.
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write("0")
            handle.flush()
            os.fsync(handle.fileno())
        handle.seek(0)
        _msvcrt.locking(handle.fileno(), _msvcrt.LK_LOCK, 1)
        return
    # Never silently append without a CAS lock on an unknown host family.
    raise LedgerError("LOCAL_CAS_LOCK_UNAVAILABLE")


def _release_local_lock(handle: Any) -> None:
    if _fcntl is not None:
        _fcntl.flock(handle.fileno(), _fcntl.LOCK_UN)
    elif _msvcrt is not None:  # pragma: no cover - Windows-only runtime path.
        handle.seek(0)
        _msvcrt.locking(handle.fileno(), _msvcrt.LK_UNLCK, 1)


def _append_event(root: Path | str, event: dict[str, Any], expected_heads: Iterable[str] | str | None) -> dict[str, Any]:
    """Atomically append one event under a local CAS precondition.

    A remote worktree can still create a divergent event branch before Git
    merges its event file.  That is retained and surfaced as ambiguity; it is
    never overwritten by this function.
    """

    with _open_legacy_bootstrap_lock(root) as bootstrap_lock:
        _acquire_local_lock(bootstrap_lock)
        try:
            _raise_if_legacy_bootstrap_pending(root)
            directory = events_path(root)
            directory.mkdir(parents=True, exist_ok=True)
            lock_path = directory.parent / LOCK_FILE
            lock_path.touch(exist_ok=True)
            with lock_path.open("a+") as lock:
                _acquire_local_lock(lock)
                try:
                    _raise_if_legacy_bootstrap_pending(root)
                    actual_heads = graph_heads(root)
                    normalized_expected = normalize_heads(expected_heads)
                    if not normalized_expected:
                        normalized_expected = (GENESIS,) if actual_heads == (GENESIS,) else ()
                    if normalized_expected != actual_heads:
                        raise StaleGraphHead(
                            "STALE_GRAPH_HEAD:expected=" + ",".join(normalized_expected) + ";actual=" + ",".join(actual_heads)
                        )
                    sealed = seal_event(event, actual_heads)
                    existing_events = [] if actual_heads == (GENESIS,) else _load_event_files(directory)
                    build_graph([*existing_events, sealed])
                    _write_event_file(directory, sealed)
                    return sealed
                finally:
                    _release_local_lock(lock)
        finally:
            _release_local_lock(bootstrap_lock)


def append_event(root: Path | str, event: dict[str, Any], expected_heads: Iterable[str] | str | None) -> dict[str, Any]:
    """Append a V4 event through the shared in-process CAS writer.

    This function is the one place a sealed event reaches the ledger, and every
    dedicated writer below delegates to it.  It is deliberately *not* the
    authority boundary: an in-process caller is already inside the
    implementation, and :func:`write_unchecked_event` sits beside it for tests
    that must model a divergent worktree branch.  The boundary operators and
    skills actually reach is :func:`append_lifecycle_event`, which the ``append``
    CLI command routes to.

    The one refusal kept here is the verification closure, because it predates
    that boundary and its error string is part of the published CLI contract.
    That transition must enter through :func:`append_verification_event`, the
    narrow adapter used by the ``impl-verify-record`` CLI command.  This is a
    workflow authority boundary, not a claim that an untrusted actor with
    arbitrary repository write access cannot alter local source files.
    """

    if isinstance(event, dict) and event.get("event_type") == "verification_recorded":
        raise _error("VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER")
    return _append_event(root, event, expected_heads)


PROVENANCE_EVENT_WRITERS: dict[str, str] = {
    "project_registered": "ingest-review",
    "repository_registered": "ingest-review",
    "artifact_registered": "register-artifact",
    "review_ingested": "ingest-review",
    "findings_observed": "ingest-findings",
    "review_merged": "ingest-merged-review",
    "integration_recorded": "record-integration",
    "verification_recorded": "impl-verify-record",
}


def append_lifecycle_event(
    root: Path | str, event: dict[str, Any], expected_heads: Iterable[str] | str | None
) -> dict[str, Any]:
    """Append an ordinary lifecycle event; refuse every provenance-establishing one.

    **The criterion.** An event type is *provenance-establishing* when both of
    these hold: it makes something outside the event log authoritative inside it
    — finalized bytes, a repository identity, a working tree's state, or a
    verification outcome — **and** there is a check on that outside thing which
    :meth:`Graph.apply` provably cannot run, because ``apply`` sees only events.
    Each such type is listed in :data:`PROVENANCE_EVENT_WRITERS` with the
    command that owns it, and every one of those writers exists to run exactly
    that missing check immediately before the CAS append.

    Every other type is an *ordinary lifecycle record*: it asserts a relation
    between things the graph already holds, so ``apply`` decides it in full and
    a generic append grants no unchecked authority.  ``run_recorded`` is the
    load-bearing example — run type, status, ref set and input artifacts are all
    validated against events already admitted — which is why the out-of-pipeline
    movement route still records its integration run through this writer.

    Two types satisfy the first half of the criterion and not the second, and
    are deliberately left here rather than handed an empty writer:
    ``repository_component_registered``, which widens the ref set of a
    repository a dedicated writer already admitted and has no artifact, digest
    or manifest bound to it; and ``release_recorded``, whose ``live_evidence``
    is free text.  Both are unguarded imports on the record, not reclassified.
    """

    event_type = event.get("event_type") if isinstance(event, dict) else None
    # A non-string ``event_type`` can never match a writer key, so narrowing here
    # changes nothing except making that reasoning visible.
    command = PROVENANCE_EVENT_WRITERS.get(event_type) if isinstance(event_type, str) else None
    if command is not None and event_type != "verification_recorded":
        raise _error(f"PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:{event_type}:{command}")
    return append_event(root, event, expected_heads)


def append_verification_event(
    root: Path | str, event: dict[str, Any], expected_heads: Iterable[str] | str | None
) -> dict[str, Any]:
    """Append the sole workflow event that may close a V4 case.

    The producer marker is stamped here instead of being caller-selected.  The
    model still validates the complete immutable evidence chain; this helper
    only prevents ``start-impl`` or a generic ``append`` invocation from
    accidentally claiming the ``impl-verify`` role.
    """

    if not isinstance(event, dict) or event.get("event_type") != "verification_recorded":
        raise _error("IMPL_VERIFY_WRITER_REQUIRES_VERIFICATION_EVENT")
    raw = copy.deepcopy(event)
    payload = raw.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    supplied_emitter = payload.get("emitted_by")
    if supplied_emitter is not None and supplied_emitter != "impl-verify":
        raise _error("VERIFICATION_WRITER_MISMATCH")
    payload["emitted_by"] = "impl-verify"
    return _append_event(root, raw, expected_heads)


def append_integration_event(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    receipt_file: Path | str,
) -> dict[str, Any]:
    """Append an integration only after re-reading its receipt's raw bytes.

    ``integration_recorded`` is the event that moves ``current_refs`` onto code
    the graph did not produce, so its receipt is the only evidence that the
    movement happened at all.  :meth:`Graph._apply_integration` compares the
    declared proof digest against the digest recorded when the receipt was
    registered — two copies of the same claim, both inside the graph.  Nothing
    re-reads the file, so a receipt edited after registration would integrate
    under its old digest.

    This writer performs the one check the model cannot: the bytes on disk right
    now must still hash to what the event declares.  It is the same proof
    ``verify-artifact`` gives, taken at the moment the code head actually moves.
    """

    from .snapshot import SnapshotError, file_digest

    if not isinstance(event, dict) or event.get("event_type") != "integration_recorded":
        raise _error("INTEGRATION_WRITER_REQUIRES_INTEGRATION_EVENT")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    declared_digest = validate_digest(
        payload.get("integration_proof_digest"), "integration.integration_proof_digest"
    )
    try:
        actual_digest = file_digest(receipt_file)
    except SnapshotError as exc:
        raise LedgerError(str(exc)) from exc
    if declared_digest != actual_digest:
        raise _error("INTEGRATION_RECEIPT_BYTES_MISMATCH")
    return _append_event(root, event, expected_heads)


def register_finalized_artifact(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
) -> dict[str, Any]:
    """Register an artifact only when its declared digest matches final bytes.

    The local filename is deliberately an invocation input, never persisted in
    the graph.  The event retains only a portable document locator and the raw
    byte digest, so a later host can verify a copied artifact independently.
    """

    from .snapshot import SnapshotError, file_digest

    if not isinstance(event, dict) or event.get("event_type") != "artifact_registered":
        raise _error("FINALIZED_ARTIFACT_REQUIRES_ARTIFACT_EVENT")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    try:
        actual_digest = file_digest(artifact_file)
    except SnapshotError as exc:
        raise LedgerError(str(exc)) from exc
    declared_digest = payload.get("content_digest")
    if declared_digest != actual_digest:
        raise _error("ARTIFACT_DIGEST_BYTES_MISMATCH")
    return append_event(root, event, expected_heads)


def verify_finalized_artifact(root: Path | str, artifact_id: str, artifact_file: Path | str) -> dict[str, Any]:
    """Detect a post-registration mutation without trusting a mutable path."""

    from .snapshot import SnapshotError, file_digest

    graph = load_graph(root)
    artifact = graph._artifact(artifact_id)
    try:
        actual_digest = file_digest(artifact_file)
    except SnapshotError as exc:
        return {"status": "unavailable", "reasons": [str(exc)]}
    if actual_digest != artifact["content_digest"]:
        return {
            "status": "invalid",
            "reasons": ["ARTIFACT_BYTES_MUTATED"],
            "artifact_id": artifact_id,
            "expected_digest": artifact["content_digest"],
            "actual_digest": actual_digest,
        }
    return {"status": "complete", "artifact_id": artifact_id, "content_digest": actual_digest}


def _expected_initialization_events(
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    project: dict[str, str] = {"project_id": project_id, "project_key": project_key}
    if initiative_id is not None:
        project["initiative_id"] = initiative_id
    refs = validate_ref_set(initial_ref_set, "initial_ref_set")
    if any(ref["repo_id"] != repo_id for ref in refs):
        raise _error("REPO_SCOPE_MISMATCH")
    project_event = seal_event(
        {
            "event_id": "evt_project_" + hashlib.sha256(project_id.encode()).hexdigest()[:16],
            "event_type": "project_registered",
            "project": project,
            "scope": [],
            "payload": {},
        },
        GENESIS,
    )
    repository_event = seal_event(
        {
            "event_id": "evt_repo_" + hashlib.sha256(repo_id.encode()).hexdigest()[:16],
            "event_type": "repository_registered",
            "project": project,
            "scope": [{"repo_id": repo_id, "component": ref["component"]} for ref in refs],
            "payload": {"repo_id": repo_id, "repo_key": repo_key, "initial_ref_set": refs},
        },
        project_event["event_id"],
    )
    # Validate the whole batch before the first durable event file exists.
    build_graph([project_event, repository_event])
    return project_event, repository_event


def _same_event(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return canonical_json(left) == canonical_json(right)


def _initialization_inputs_match(
    events: tuple[dict[str, Any], dict[str, Any]],
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None,
) -> bool:
    expected_project: dict[str, str] = {"project_id": project_id, "project_key": project_key}
    if initiative_id is not None:
        expected_project["initiative_id"] = initiative_id
    try:
        expected_refs = validate_ref_set(initial_ref_set, "initial_ref_set")
    except GraphError:
        return False
    project_event, repository_event = events
    return (
        project_event["project"] == expected_project
        and repository_event["project"] == expected_project
        and repository_event["payload"].get("repo_id") == repo_id
        and repository_event["payload"].get("repo_key") == repo_key
        and ref_sets_equal(repository_event["payload"].get("initial_ref_set", []), expected_refs)
    )


def _recover_initialization_locked(root: Path | str) -> tuple[dict[str, Any], dict[str, Any]] | None:
    expected_events = _read_initialization_transaction(root)
    if expected_events is None:
        return None
    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    existing_events = _load_event_files(directory) if _ledger_has_event_files(root) else []
    expected_by_id = {event["event_id"]: event for event in expected_events}
    existing_by_id = {event["event_id"]: event for event in existing_events}
    if set(existing_by_id) - set(expected_by_id):
        raise LedgerError("INITIALIZATION_RECOVERY_CONFLICT")
    for event_id, existing in existing_by_id.items():
        if not _same_event(existing, expected_by_id[event_id]):
            raise LedgerError("INITIALIZATION_RECOVERY_CONFLICT")
    for event in expected_events:
        if event["event_id"] not in existing_by_id:
            _write_event_file(directory, event)
    restored = _load_event_files(directory)
    if {event["event_id"] for event in restored} != set(expected_by_id):
        raise LedgerError("INITIALIZATION_RECOVERY_INCOMPLETE")
    build_graph(restored)
    transaction = initialization_transaction_path(root)
    try:
        transaction.unlink()
        directory_descriptor = os.open(transaction.parent, os.O_RDONLY)
        try:
            os.fsync(directory_descriptor)
        finally:
            os.close(directory_descriptor)
    except OSError as exc:
        raise LedgerError("INITIALIZATION_JOURNAL_CLEANUP_FAILED") from exc
    return expected_events[0], expected_events[1]


def recover_initialization(root: Path | str) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """Finish exactly the initialization batch recorded in its recovery journal."""

    with _open_legacy_bootstrap_lock(root) as bootstrap_lock:
        _acquire_local_lock(bootstrap_lock)
        try:
            _raise_if_legacy_bootstrap_pending(root)
            directory = events_path(root)
            directory.mkdir(parents=True, exist_ok=True)
            lock_path = directory.parent / LOCK_FILE
            lock_path.touch(exist_ok=True)
            with lock_path.open("a+") as lock:
                _acquire_local_lock(lock)
                try:
                    return _recover_initialization_locked(root)
                finally:
                    _release_local_lock(lock)
        finally:
            _release_local_lock(bootstrap_lock)


def init_ledger(
    root: Path | str,
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    _raise_if_legacy_bootstrap_pending(root)
    expected_project, expected_repository = _expected_initialization_events(
        project_id=project_id,
        project_key=project_key,
        repo_id=repo_id,
        repo_key=repo_key,
        initial_ref_set=initial_ref_set,
        initiative_id=initiative_id,
    )
    with _open_legacy_bootstrap_lock(root) as bootstrap_lock:
        _acquire_local_lock(bootstrap_lock)
        try:
            _raise_if_legacy_bootstrap_pending(root)
            directory = events_path(root)
            directory.mkdir(parents=True, exist_ok=True)
            lock_path = directory.parent / LOCK_FILE
            lock_path.touch(exist_ok=True)
            with lock_path.open("a+") as lock:
                _acquire_local_lock(lock)
                try:
                    _raise_if_legacy_bootstrap_pending(root)
                    recovered = _recover_initialization_locked(root)
                    if recovered is not None:
                        if not _initialization_inputs_match(
                            recovered,
                            project_id=project_id,
                            project_key=project_key,
                            repo_id=repo_id,
                            repo_key=repo_key,
                            initial_ref_set=initial_ref_set,
                            initiative_id=initiative_id,
                        ):
                            raise GraphError("INITIALIZATION_RECOVERY_INPUT_MISMATCH")
                        return recovered
                    if _ledger_has_event_files(root):
                        graph = load_graph(root)
                        actual_project = next(
                            (event for event in graph.events.values() if event["event_type"] == "project_registered"), None
                        )
                        actual_repository = next(
                            (event for event in graph.events.values() if event["event_type"] == "repository_registered"), None
                        )
                        if actual_project and actual_repository and _same_event(actual_project, expected_project) and _same_event(
                            actual_repository, expected_repository
                        ):
                            return actual_project, actual_repository
                        raise GraphError("LEDGER_ALREADY_INITIALIZED")
                    transaction = {
                        "schema": "review-lineage/v4-initialization",
                        "events": [expected_project, expected_repository],
                    }
                    transaction["digest"] = sha256({"schema": transaction["schema"], "events": transaction["events"]})
                    write_atomic_json(initialization_transaction_path(root), transaction)
                    recovered = _recover_initialization_locked(root)
                    assert recovered is not None
                    return recovered
                finally:
                    _release_local_lock(lock)
        finally:
            _release_local_lock(bootstrap_lock)


def write_unchecked_event(root: Path | str, event: dict[str, Any]) -> dict[str, Any]:
    """Test helper for simulating independently-created worktree branches.

    Production code uses :func:`append_event`; tests use this helper only to
    model what happens after two valid event files from different worktrees are
    merged into the same repository.
    """

    sealed = seal_event(event, event.get("parents", []))
    _write_event_file(events_path(root), sealed)
    return sealed
