"""Closed vocabularies, error types and validators of the V4 event schema.

This is the bottom layer of the package: it names what a V4 event may say and
refuses everything else, and it knows nothing about the ledger on disk, the
projection, or the writers.  Keeping it here is what lets
:mod:`lineage.projection_handlers` and :mod:`lineage.model` share one definition
of every rule without importing each other in a cycle.

Every name below is re-exported from :mod:`lineage.model`, which stays the
import site the rest of the package and the test suite already use.
"""

from __future__ import annotations

import re
from typing import Any

from .profile_instrumentation import increment

ID_PATTERN = re.compile(r"^[a-z][a-z0-9_-]{2,127}$")
SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")
GIT_PATTERN = re.compile(r"^git:[0-9a-f]{40}(?:[0-9a-f]{24})?$")
GIT_TREE_PATTERN = re.compile(r"^git-tree:[0-9a-f]{40}(?:[0-9a-f]{24})?$")
TREE_PATTERN = re.compile(r"^tree:sha256:[0-9a-f]{64}$")
RFC3339_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})$"
)
DOCUMENT_REF_PATTERN = re.compile(
    r"^repo:[A-Za-z0-9._/-]+@(?:git:[0-9a-f]{40}(?:[0-9a-f]{24})?|sha256:[0-9a-f]{64}):[A-Za-z0-9._/-]+$"
)

# Keep the evidence axis closed.  A human-facing word such as "unresolved"
# describes a case result, not the evidence that established it; persisting it
# as an evidence state made consumers handle an open-ended schema.
EVIDENCE_STATES = frozenset(
    {"unverified", "verified", "failed", "flaky", "environmental", "inconclusive"}
)
ATTEMPT_WORK_STATES = frozenset(
    {"planned", "in_progress", "implemented", "blocked", "abandoned"}
)
VERIFY_OUTCOMES = frozenset(
    {"passed", "partial", "failed", "flaky", "environmental", "inconclusive"}
)

# A root admitted from something narrower than a review of the code.  The set is
# closed on purpose: each member is an artifact type that records observations a
# pipeline skill already holds, so a skill can start the graph from what it has
# instead of commissioning an audit.  A plan is deliberately absent — a guide
# states intent nobody observed against code.  A review is absent too, including
# a scoped one: narrowing a review's area list is a scope statement, not a lesser
# kind of evidence, so it produces an ordinary full root and no warning.
#
# `proposal` is the one member that observed no code at all: it is the
# operator's own intent, finalized and hashed, never a reading of the tree.
# The other four saw *some* code and less than a full review would; leaving
# `proposal` out of this set was the actual defect, because it inverted the
# relation the marker exists to state — the root with the least evidence
# carried no warning, while every partial-but-real observation carried one
# forever.  It is admitted here under the same mechanism rather than a second
# one: a reader already tells it apart from the other four by the
# `source_kind` value itself (`ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:proposal`
# is never the string any other kind produces), and a bespoke warning code
# would cost a second resolver/linter branch for a distinction the value
# already carries.
ROOT_BOOTSTRAP_SOURCE_KINDS = frozenset(
    {
        "verification_report",
        "implementation_report",
        "delta_review",
        "session_note",
        "proposal",
    }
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

# Artifact types `/impl-guide` may name as the source of a plan.
#
# Every artifact type that can open a case must be plannable, or the graph
# admits findings it can never act on.  `merged_review` and `legacy` are
# plannable without opening cases, which is why this set is not simply
# `CASE_OPENING_ARTIFACT_TYPES`: the containment that matters runs one way, and
# `tests/test_lineage_v4_planning_window.py` asserts that direction rather than
# equality.
#
# It lives here, in the layer both readers import, because the decision had
# drifted into *three* places and the third was never widened.  The resolver
# admitted a `proposal` and an `implementation_report`; `_apply_artifact` gated
# the same decision on its own inline literal that knew neither.  A preflight
# therefore returned `complete` and the write that followed returned
# `GUIDE_SOURCE_ARTIFACT_TYPE_MISMATCH` — so the operator-proposal route could
# open capability cases and could never register the plan that delivered them.
# One constant is the fix; `tests/test_lineage_v4_planning_window.py` asserts
# that no module carries a second literal of these types, because a fix that
# names its sites is how this happened twice.
GUIDE_SOURCE_ARTIFACT_TYPES = frozenset(
    {
        "review",
        "merged_review",
        "verification_report",
        "implementation_report",
        "legacy",
        "proposal",
    }
)

# Run types whose output was written against real code, and may therefore carry
# an observation. The counterpart of `CASE_OPENING_ARTIFACT_TYPES` on the run
# side, and named once because the two sites that ask this used to disagree: a
# `findings_observed` event from an implementation run passed its own check and
# was then refused by `_apply_observation`, so an implementation report could
# never open a case despite being admitted by every other rule.
OBSERVING_RUN_TYPES = frozenset(
    {"review", "verification", "implementation", "proposal"}
)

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
VERIFIED_OUTCOME_BY_KIND = {
    "defect": "verified_resolved",
    "capability": "verified_delivered",
}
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

    This lives below the projection because both the writer
    (:meth:`lineage.model.Graph._apply_verification`) and the read-only resolver
    must decide it identically; two copies of this rule is how the contradiction
    it repairs got in.
    """

    # The cache is intentionally local to one semantic query.  It cannot leak a
    # ref signature across graphs or calls, while it makes the measured cost of
    # repeatedly asking whether a carried state has already been seen explicit.
    # This preserves the old equality semantics exactly: cache keys are object
    # identities and cached values remain canonical `revision_signature`s.
    signature_cache: dict[int, tuple[tuple[str, str, str, str, str], ...]] = {}

    def signature(
        ref_set: list[dict[str, Any]],
    ) -> tuple[tuple[str, str, str, str, str], ...]:
        cache_key = id(ref_set)
        cached = signature_cache.get(cache_key)
        if cached is not None:
            increment("cache.ref_signature_hits")
            return cached
        increment("cache.ref_signature_misses")
        value = revision_signature(ref_set)
        signature_cache[cache_key] = value
        return value

    reached = [verified_ref_set]
    reached_signatures = {signature(verified_ref_set)}
    growing = True
    while growing:
        growing = False
        for move in head_moves:
            increment("carry.traversal_edges")
            if move.get("operation") not in CARRY_FORWARD_OPERATIONS:
                increment("carry.non_carry_edges")
                continue
            target, previous = move.get("to"), move.get("from")
            if not target or not previous:
                continue
            if signature(target) not in reached_signatures:
                continue
            previous_signature = signature(previous)
            if previous_signature in reached_signatures:
                continue
            reached.append(previous)
            reached_signatures.add(previous_signature)
            increment("carry.reached_states")
            growing = True
    return reached


class LedgerError(RuntimeError):
    """The ledger cannot be trusted or read."""


class GraphError(ValueError):
    """An event violates the V4 graph contract."""


class StaleGraphHead(GraphError):
    """A compare-and-swap precondition no longer matches the event frontier."""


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
    if any(
        token in lowered
        for token in (
            "latest",
            "@head",
            " head",
            "/head",
            "branch:",
            "ref:main",
            "ref:master",
        )
    ):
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


def revision_signature(
    ref_set: list[dict[str, Any]],
) -> tuple[tuple[str, str, str, str, str], ...]:
    increment("signature.calls")
    increment("signature.refs", len(ref_set))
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
        if (
            component in {".", ".."}
            or component.startswith("/")
            or ".." in component.split("/")
        ):
            raise _error(f"INVALID_COMPONENT:{label}[{index}].component")
        ref = {
            "repo_id": repo_id,
            "component": component,
            "head": require_immutable_ref(
                raw.get("head"), f"{label}[{index}].head", kind="head"
            ),
            "tree": require_immutable_ref(
                raw.get("tree"), f"{label}[{index}].tree", kind="tree"
            ),
            "content_digest": require_immutable_ref(
                raw.get("content_digest"),
                f"{label}[{index}].content_digest",
                kind="content",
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


def ref_set_matches_current(
    ref_set: list[dict[str, Any]], current: dict[tuple[str, str], dict[str, Any]]
) -> bool:
    for ref in ref_set:
        existing = current.get(revision_key(ref))
        if existing is None or revision_signature([existing]) != revision_signature(
            [ref]
        ):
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

    Both the ingress precheck and :meth:`lineage.model.Graph._apply_observation`
    must decide this identically — the same reason :func:`heads_carried_into` is
    shared with the resolver, and the reason it is one function here rather than
    two.
    """

    if ref_set_matches_current(ref_set, current):
        return True
    return any(
        ref_sets_equal(ref_set, state)
        for state in heads_carried_into(head_moves, list(current.values()))
    )


def ref_snapshot_signature(
    current: dict[tuple[str, str], dict[str, Any]],
) -> tuple[tuple[str, str, str, str, str], ...]:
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
