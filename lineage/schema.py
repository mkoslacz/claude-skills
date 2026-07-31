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

import contextvars
import copy
import hashlib
import heapq
import json
import re
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, SupportsIndex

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
EVIDENCE_DIGEST_CONTRACT_V1 = "attempt-progress/v1"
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


def canonical_json(value: Any) -> str:
    """Serialize one lineage digest payload in its single canonical form."""

    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value: Any) -> str:
    """Return the canonical lineage digest for a JSON-shaped value."""

    return "sha256:" + hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def attempt_progress_evidence_digest(
    attempt_id: str, work_state: str, evidence: str
) -> str:
    """Bind one v1 progress claim to its attempt, state, and literal evidence."""

    return sha256(
        {
            "attempt_id": attempt_id,
            "work_state": work_state,
            "evidence": evidence,
        }
    )


# Case kind implied by the artifact type that opened it.  A proposal names
# capability; everything else observed code that exists and reported what was
# wrong with it.
CASE_KIND_BY_ARTIFACT_TYPE = {"proposal": "capability"}


# A signature is deliberately a value, not an object identity.  It is safe to
# use as a dictionary key, immutable once made, and is exactly the ordering the
# V4 protocol has always exposed through ``revision_signature``.
RefSignature = tuple[tuple[str, str, str, str, str], ...]


@dataclass
class RefSignaturePool:
    """Intern signatures for exactly one replay without retaining another one.

    A process-global cache would be a quiet authority leak: a long-running
    host could accidentally let a later graph answer from an earlier graph's
    mutable projection.  The context-local pool instead exists only while one
    :func:`lineage.model.build_graph` is applying events.  Equal ref sets in
    that replay share the same immutable tuple; a fresh load gets a fresh pool.
    """

    values: dict[RefSignature, RefSignature] = field(default_factory=dict)

    def intern(self, value: RefSignature) -> RefSignature:
        existing = self.values.get(value)
        if existing is not None:
            increment("cache.ref_signature_hits")
            return existing
        increment("cache.ref_signature_misses")
        self.values[value] = value
        return value


_ACTIVE_REF_SIGNATURE_POOL: contextvars.ContextVar[RefSignaturePool | None] = (
    contextvars.ContextVar("lineage_ref_signature_pool", default=None)
)


@contextmanager
def replay_ref_signatures() -> Iterator[RefSignaturePool]:
    """Bind a non-leaking signature pool to one graph replay."""

    existing = _ACTIVE_REF_SIGNATURE_POOL.get()
    if existing is not None:
        # A writer validates one candidate against the projection it just
        # replayed.  That is still one replay, not a second graph, so retain
        # the same pool for the candidate's validated ref sets.
        yield existing
        return
    pool = RefSignaturePool()
    token = _ACTIVE_REF_SIGNATURE_POOL.set(pool)
    try:
        yield pool
    finally:
        _ACTIVE_REF_SIGNATURE_POOL.reset(token)


def _intern_ref_signature(value: RefSignature) -> RefSignature:
    pool = _ACTIVE_REF_SIGNATURE_POOL.get()
    if pool is None:
        # A direct schema helper call has no replay to share with.  It still
        # receives an immutable value, but must not extend a cache beyond the
        # call that owns it.
        increment("cache.ref_signature_misses")
        return value
    return pool.intern(value)


class TrackedRef(dict[str, str]):
    """A normal JSON dictionary that invalidates its parent ref-set cache.

    ``validate_ref_set`` has always returned ordinary mutable list/dict-shaped
    values.  Freezing those values would make a signature cache correct at the
    cost of breaking callers that legitimately prepare a sidecar by copying and
    editing a returned ref set.  A tracked dictionary instead preserves that
    public behaviour while making a stale cached signature impossible.
    """

    __slots__ = ("_owner",)

    def __init__(self, value: dict[str, str], owner: ValidatedRefSet) -> None:
        super().__init__(value)
        self._owner = owner

    def _changed(self) -> None:
        self._owner._invalidate_signature()

    def __setitem__(self, key: str, value: str) -> None:
        super().__setitem__(key, value)
        self._changed()

    def __delitem__(self, key: str) -> None:
        super().__delitem__(key)
        self._changed()

    def __ior__(self, value: Any) -> TrackedRef:  # type: ignore[override, misc]
        super().__ior__(value)
        self._changed()
        return self

    def clear(self) -> None:
        super().clear()
        self._changed()

    def pop(self, key: str, default: Any = ...) -> str:
        result = super().pop(key) if default is ... else super().pop(key, default)
        self._changed()
        return result

    def popitem(self) -> tuple[str, str]:
        result = super().popitem()
        self._changed()
        return result

    def setdefault(self, key: str, default: Any = None) -> str:
        exists = key in self
        result = super().setdefault(key, default)
        if not exists:
            self._changed()
        return result

    def update(
        self,
        other: Any = None,
        /,
        **kwargs: str,
    ) -> None:
        if other is not None:
            super().update(other)
        if kwargs:
            super().update(kwargs)
        if other is not None or kwargs:
            self._changed()

    def __deepcopy__(self, memo: dict[int, Any]) -> dict[str, str]:
        # A copied ref must be adopted by its copied list, not keep a callback
        # into this projection.  ``ValidatedRefSet.__deepcopy__`` does that.
        copied = copy.deepcopy(dict(self), memo)
        memo[id(self)] = copied
        return copied


class ValidatedRefSet(list[dict[str, Any]]):
    """A mutable JSON ref list with a lazily invalidated immutable signature.

    The signature is an internal replay optimization, not a new public
    immutability contract.  Mutations through either the list or one of its
    dictionaries invalidate it; the next use rebuilds and interns an immutable
    value in the active replay pool.  This keeps old list/dict compatibility
    without ever letting an edited ref set use a stale cache key.
    """

    __slots__ = ("_signature",)

    def __init__(self, values: list[dict[str, Any]], signature: RefSignature) -> None:
        super().__init__()
        self._signature: RefSignature | None = signature
        super().extend(self._tracked(value) for value in values)

    def _tracked(self, value: dict[str, Any]) -> TrackedRef:
        return TrackedRef(dict(value), self)

    def _invalidate_signature(self) -> None:
        self._signature = None

    @property
    def signature(self) -> RefSignature:
        signature = self._signature
        if signature is None:
            signature = _intern_ref_signature(
                tuple(
                    sorted(
                        (
                            item["repo_id"],
                            item["component"],
                            item["head"],
                            item["tree"],
                            item["content_digest"],
                        )
                        for item in self
                    )
                )
            )
            self._signature = signature
        return signature

    def __deepcopy__(self, memo: dict[int, Any]) -> ValidatedRefSet:
        copied = ValidatedRefSet([], self._signature or self.signature)
        memo[id(self)] = copied
        for value in self:
            list.append(copied, copied._tracked(copy.deepcopy(dict(value), memo)))
        return copied

    def __setitem__(self, index: Any, value: Any) -> None:
        if isinstance(index, slice):
            super().__setitem__(index, [self._tracked(item) for item in value])
        else:
            super().__setitem__(index, self._tracked(value))
        self._invalidate_signature()

    def __delitem__(self, index: Any) -> None:
        super().__delitem__(index)
        self._invalidate_signature()

    def __iadd__(  # type: ignore[override, misc]
        self, values: Iterable[dict[str, Any]]
    ) -> ValidatedRefSet:
        self.extend(values)
        return self

    def __imul__(self, amount: SupportsIndex) -> ValidatedRefSet:
        super().__imul__(amount)
        self._invalidate_signature()
        return self

    def append(self, value: dict[str, Any]) -> None:
        super().append(self._tracked(value))
        self._invalidate_signature()

    def clear(self) -> None:
        super().clear()
        self._invalidate_signature()

    def extend(self, values: Iterable[dict[str, Any]]) -> None:
        super().extend(self._tracked(value) for value in values)
        self._invalidate_signature()

    def insert(self, index: SupportsIndex, value: dict[str, Any]) -> None:
        super().insert(index, self._tracked(value))
        self._invalidate_signature()

    def pop(self, index: SupportsIndex = -1) -> dict[str, Any]:
        result = super().pop(index)
        self._invalidate_signature()
        return result

    def remove(self, value: dict[str, Any]) -> None:
        super().remove(value)
        self._invalidate_signature()

    def reverse(self) -> None:
        super().reverse()
        self._invalidate_signature()

    def sort(self, *args: Any, **kwargs: Any) -> None:
        super().sort(*args, **kwargs)
        self._invalidate_signature()


@dataclass
class CarriedHeadIndex:
    """Per-projection reverse carry index with memoized closure queries.

    The index deliberately records all moves, including non-carry barriers.
    Only allowed operations enter ``reverse``; this makes a revert, rollback
    or override stop reachability exactly as the historical scan did.  The
    closure cache is invalidated on every appended head movement and is owned
    by the projection that built it, never by a module global.
    """

    reverse: dict[RefSignature, list[tuple[int, RefSignature]]] = field(
        default_factory=dict
    )
    ref_sets: dict[RefSignature, list[dict[str, Any]]] = field(default_factory=dict)
    closures: dict[RefSignature, tuple[RefSignature, ...]] = field(default_factory=dict)
    sequence: int = 0
    non_carry_edges: int = 0

    def _remember(self, ref_set: list[dict[str, Any]]) -> RefSignature:
        signature = revision_signature(ref_set)
        self.ref_sets.setdefault(signature, ref_set)
        return signature

    def add(
        self,
        operation: str,
        previous: list[dict[str, Any]],
        target: list[dict[str, Any]],
    ) -> None:
        """Record one movement and invalidate only this projection's memo."""

        # Malformed/public helper input historically skipped a movement unless
        # both endpoints were non-empty.  Keep that observable behavior rather
        # than turning an empty state into a new reachable signature.
        if not previous or not target:
            return
        previous_signature = self._remember(previous)
        target_signature = self._remember(target)
        self.sequence += 1
        if operation in CARRY_FORWARD_OPERATIONS:
            self.reverse.setdefault(target_signature, []).append(
                (self.sequence, previous_signature)
            )
            # Only a closure that had already reached this edge's target can
            # gain the new predecessor.  A revert/rollback/override never
            # changes the reverse graph, and an unrelated cached target stays
            # valid; clearing the whole memo on every movement would discard
            # the work IMPL-4 is meant to retain.
            affected = [
                query
                for query, closure in self.closures.items()
                if target_signature in closure
            ]
            for query in affected:
                del self.closures[query]
        else:
            self.non_carry_edges += 1

    def carried_into(self, target: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
        """Return the historical closure in its original fixed-point order."""

        target_signature = self._remember(target)
        cached = self.closures.get(target_signature)
        if cached is not None:
            increment("carry.closure_hits")
            increment("carry.non_carry_edges", self.non_carry_edges)
            return [self.ref_sets[signature] for signature in cached]
        increment("carry.closure_misses")
        # The old scan inspected non-carry moves on every query and surfaced
        # them in the diagnostic counters.  The index does not traverse them,
        # but retaining this counter makes before/after profile receipts
        # comparable without reintroducing the scan.
        increment("carry.non_carry_edges", self.non_carry_edges)
        # The legacy implementation repeatedly scanned ``head_moves`` from
        # left to right.  A predecessor discovered at sequence ``s`` could
        # feed an edge later in that same scan, while an earlier edge waited
        # for the next scan.  Plain breadth-first traversal loses that public
        # ordering.  ``arrival=(pass, sequence)`` encodes the old scan exactly:
        # an edge after its target's arrival fires in the same pass; an earlier
        # edge fires one pass later.  The reverse queues are already append
        # ordered, and the heap orders only candidate arrivals — no carried
        # walk sorts its input.
        reached: list[RefSignature] = []
        best_arrival: dict[RefSignature, tuple[int, int]] = {target_signature: (0, -1)}
        pending: list[tuple[int, int, int, RefSignature]] = [
            (0, -1, 0, target_signature)
        ]
        tie_breaker = 0
        while pending:
            pass_number, arrival_sequence, _tie, current = heapq.heappop(pending)
            if best_arrival.get(current) != (pass_number, arrival_sequence):
                continue
            reached.append(current)
            if current != target_signature:
                # The old fixed-point scan counted one actual discovery, not
                # every possible path queued before the best arrival won.
                increment("carry.reached_states")
            for sequence, previous in self.reverse.get(current, []):
                increment("carry.traversal_edges")
                arrival = (
                    (pass_number, sequence)
                    if sequence > arrival_sequence
                    else (pass_number + 1, sequence)
                )
                known = best_arrival.get(previous)
                if known is not None and known <= arrival:
                    continue
                best_arrival[previous] = arrival
                tie_breaker += 1
                heapq.heappush(
                    pending,
                    (arrival[0], arrival[1], tie_breaker, previous),
                )
        immutable = tuple(reached)
        self.closures[target_signature] = immutable
        return [self.ref_sets[signature] for signature in immutable]


def carried_head_index(
    head_moves: list[dict[str, Any]],
) -> CarriedHeadIndex:
    """Build a disposable index for callers outside a materialized graph."""

    index = CarriedHeadIndex()
    for move in head_moves:
        operation = move.get("operation")
        previous = move.get("from")
        target = move.get("to")
        if (
            isinstance(operation, str)
            and isinstance(previous, list)
            and isinstance(target, list)
        ):
            index.add(operation, previous, target)
    return index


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

    # Non-projection callers retain the public helper.  They receive a fresh
    # disposable index, while a materialized ``Graph`` reuses its own index and
    # memo through ``Graph.heads_carried_into`` below.
    return carried_head_index(head_moves).carried_into(verified_ref_set)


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
) -> RefSignature:
    increment("signature.calls")
    increment("signature.refs", len(ref_set))
    if isinstance(ref_set, ValidatedRefSet):
        increment("cache.ref_signature_hits")
        return ref_set.signature
    return _intern_ref_signature(
        tuple(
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
        ref: dict[str, str] = {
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
    normalized = sorted(refs, key=revision_key)
    signature = _intern_ref_signature(
        tuple(
            (
                item["repo_id"],
                item["component"],
                item["head"],
                item["tree"],
                item["content_digest"],
            )
            for item in normalized
        )
    )
    return ValidatedRefSet(normalized, signature)


def ref_sets_equal(left: list[dict[str, Any]], right: list[dict[str, Any]]) -> bool:
    return revision_signature(left) == revision_signature(right)


def ref_set_matches_current(
    ref_set: list[dict[str, Any]], current: dict[tuple[str, str], dict[str, Any]]
) -> bool:
    for ref in ref_set:
        existing = current.get(revision_key(ref))
        # Both values entered through ``validate_ref_set``.  Comparing their
        # fixed five-field dictionaries is equivalent to building and sorting
        # two one-item signatures, but avoids a hot-path allocation entirely.
        if existing is None or existing != ref:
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
