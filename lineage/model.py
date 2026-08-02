#!/usr/bin/env python3
"""V4 append-only event graph.

The graph deliberately materializes state from immutable, content-addressed
event bytes on every read.  It has no registry, no ``latest`` selector and no
dependency on a semantic index.  After the explicit V4 cutover, authoritative
transactions live under the repository's Git-ref sidecar; pre-cutover event
files remain a byte-preserved read-only import source.  A normal append is a
compare-and-swap against the current event frontier; concurrent worktrees can
therefore retain two heads, which requires an explicit reconciliation event
rather than a silent overwrite.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import os
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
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


from .projection_handlers import ProjectionHandlers
from .storage import (
    SidecarError,
    git_common_dir,
    load_events as load_sidecar_events,
    repository_plane,
)
from .storage import publish_events as publish_sidecar_events
from .storage import sidecar_status

# The V4 vocabulary and its validators live in `schema.py`, one layer below both
# this module and the projection handlers, so the two can share one definition of
# every rule without importing each other.  Eleven of the names below are unused
# *here* and imported purely so that `lineage.model` stays the single import site
# the rest of the package and the test suite already use; `__all__` at the foot
# of this module is what states that, since a redundant alias is refused (PLC0414)
# and silencing the unused-import rule would hide a real one later.
from .schema import (
    CARRY_FORWARD_OPERATIONS,
    CarriedHeadIndex,
    CASE_KIND_BY_ARTIFACT_TYPE,
    CASE_OPENING_ARTIFACT_TYPES,
    GUIDE_SOURCE_ARTIFACT_TYPES,
    OBSERVING_RUN_TYPES,
    RFC3339_PATTERN,
    ROOT_BOOTSTRAP_SOURCE_KINDS,
    VERIFIED_OUTCOMES,
    GraphError,
    LedgerError,
    StaleGraphHead,
    _error,
    canonical_json,
    heads_carried_into,
    ref_set_is_current_or_carried_forward,
    ref_set_matches_current,
    ref_sets_equal,
    reject_dynamic,
    require_id,
    require_immutable_ref,
    require_string,
    revision_key,
    replay_ref_signatures,
    validate_digest,
    validate_document_ref,
    validate_ref_set,
    validate_root_bootstrap,
    sha256,
)


SCHEMA = "review-lineage/v4"
GENESIS = "GENESIS"
EVENTS_DIRECTORY = Path(".review-lineage") / "v4" / "events"
LOCK_FILE = ".append.lock"
INITIALIZATION_TRANSACTION_FILE = ".initialization-recovery.json"
# The event types one initialization transaction may hold, in chain order.  The
# third is optional and exists so a root review's receipt commits *with* the
# genesis it depends on rather than in a second transaction after it; the shape
# is closed here so a journal can never grow an unrelated event.
INITIALIZATION_BATCH_TYPES = [
    "project_registered",
    "repository_registered",
    "review_ingested",
]
VERIFICATION_BATCH_TRANSACTION_FILE = ".verification-batch-recovery.json"
VERIFICATION_BATCH_SCHEMA = "review-lineage/v4-verification-batch"
# Relation validation is a single bounded operation over both case and artifact
# graphs. One unit is one relation-map key or one directed edge, reserved before
# its deterministic sort; this bounds the traversal input as well as avoiding a
# recursive call stack. The limit is intentionally shared by both graphs so one
# candidate cannot bypass it by splitting its work across relation types.
#
# Calibration policy: the profiling fixture that set this number was a
# 512-event linear history, deliberately just above the 503 event files in the
# 2026-07-29 repository snapshot. 100,000 relation units therefore leave more
# than 195x headroom over that supported event-scale shape.
# Its concrete relation-workload margin is more than 13x: the focused validation
# test exercises 7,200 units (two disconnected 1,200-edge case chains and one
# 1,200-edge artifact chain). This does not assume one relation per event: every
# key and directed edge is charged independently. Re-profile and revise this
# policy before a supported ledger's measured key-plus-edge count reaches 10,000
# (10% of the hard limit), retaining tenfold operational headroom before a
# controlled refusal is possible.
RELATION_GRAPH_VALIDATION_WORK_BUDGET = 100_000


def utc_now() -> str:
    """Stamp an event at the true UTC instant, which is what ``Z`` promises.

    **This ledger's stamping convention.**  ``recorded_at`` is an *instant*, so
    its offset must be the writer's real offset and ``Z`` means UTC and nothing
    else.  A writer that would rather record its wall clock carries the real
    offset instead: :data:`RFC3339_PATTERN` already admits
    ``2026-07-28T13:20:01+02:00``, and :func:`_instant` compares it as the same
    moment as ``2026-07-28T11:20:01Z``.  What is never legal is wall-clock time
    *labelled* ``Z``.

    The alternative was weighed and rejected rather than skipped.  Declaring
    local-as-``Z`` this ledger's convention would need a zone the event does not
    carry, would let two hosts order the same pair of events differently, and
    would make every already-correct stamp retroactively ambiguous — a permanent
    cost, to avoid writing an offset the grammar already accepts.

    Note what the convention implies about blame.  Every stamp this function
    produces is correct, so the ~1h50m skew that froze the ingress described in
    :func:`_require_recorded_at_not_before_parents` came entirely from
    hand-authored ``--event`` documents.  "Make the pipeline write true UTC"
    would have repaired nothing: it already does, and the offending writers were
    people.
    """

    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _instant(recorded_at: str) -> datetime:
    """Parse a shape-validated ``recorded_at`` into a comparable instant.

    Comparison is on instants, never on strings: ``RFC3339_PATTERN`` admits
    ``Z``, ``+00:00`` and ``+0200``, and the same moment written three ways
    sorts three different ways lexically.
    """

    return datetime.fromisoformat(recorded_at)


def _latest_parent(
    event: dict[str, Any], candidate_parents: Iterable[dict[str, Any]]
) -> dict[str, Any] | None:
    """Return the parent whose instant is greatest, or ``None`` when there is none.

    Both clock checks below are decided against the same event — the frontier
    this write descends from — so the selection lives here once.  Duplicating it
    would be the shape this repository already records as "a fix that names its
    sites will be incomplete", arriving as two copies of a ``max`` that could
    later disagree about which parent binds.
    """

    parent_ids = set(event["parents"])
    if not parent_ids:
        return None
    return max(
        (parent for parent in candidate_parents if parent["event_id"] in parent_ids),
        # The second key only makes the reported parent deterministic when two
        # parents share a timestamp; the refusal itself depends on the first.
        key=lambda parent: (_instant(parent["recorded_at"]), parent["event_id"]),
        default=None,
    )


# How far ahead of the writing host's own UTC clock a supplied ``recorded_at``
# may sit before :func:`_require_recorded_at_not_ahead_of_writer_clock` refuses
# it.  The number is bounded from both sides rather than chosen for roundness.
#
# *Lower bound.*  It must exceed the disagreement between two hosts that both
# believe they are synchronized.  An NTP-disciplined host is within
# milliseconds, but a laptop resumed from sleep, a paused VM or a container with
# no time daemon is routinely minutes out before anyone notices.  A tolerance
# under a minute would refuse ordinary writes from ordinary machines, and a
# guard that fires on correct input gets removed.
#
# *Upper bound.*  It must be smaller than the smallest mistake it exists to
# catch.  The defect is a local wall clock relabelled ``Z``, so the error equals
# the writer's own UTC offset, and the smallest non-zero offset in civil use is
# one hour.  A tolerance anywhere near an hour admits every ``UTC+01:00`` host
# writing local-as-``Z`` — which is the defect, not an edge of it.
#
# Five minutes sits an order of magnitude above the drift a real host
# accumulates and an order of magnitude below the smallest offset it must catch,
# so it fails in neither direction.  It is also the allowance Kerberos has long
# used for the same problem: two hosts that must agree about time without
# sharing a clock.
RECORDED_AT_FUTURE_TOLERANCE = timedelta(minutes=5)


def _require_recorded_at_not_ahead_of_writer_clock(
    event: dict[str, Any], candidate_parents: Iterable[dict[str, Any]]
) -> None:
    """Refuse a write stamped further into the future than its own host or chain.

    ``validate_envelope`` checks shape, and
    :func:`_require_recorded_at_not_before_parents` checks the chain below.
    Neither ever compared ``recorded_at`` against the clock of the machine doing
    the writing, so a hand-authored event carrying local wall-clock time
    relabelled ``Z`` was accepted, became the frontier, and then refused every
    writer using :func:`utc_now` until real time caught up.  Every skewed stamp
    on this repository's ledger arrived that way; the 2026-07-28 head sat about
    two hours ahead of true UTC and blocked the next round for that long.

    **The rule: an event may inherit a future stamp from its parents, but may
    never add to one.**  The ceiling is
    ``max(utc_now() + RECORDED_AT_FUTURE_TOLERANCE, latest parent's instant)``:

    * On a healthy ledger the parents are in the past, so the ceiling is the
      host clock plus the tolerance and a future stamp is refused where it is
      written — which is the whole point of the check.
    * On a ledger whose head is *already* skewed the ceiling is that head's own
      instant, so the documented recovery — restate the parent's ``recorded_at``
      as yours — still appends.  That route was verified against the four
      ingresses rather than assumed; restating a two-hour-ahead parent is by
      definition two hours ahead of the host clock, so a bare host-clock
      comparison would have refused the one remedy the contract offers.
    * Anything past the parent on a skewed ledger is refused, which is the
      restatement rule the sibling docstring already calls "the minimal honest
      restatement, which does not extend the skew" — now enforced rather than
      advised.

    The tolerance and its derivation are at
    :data:`RECORDED_AT_FUTURE_TOLERANCE`; the short form is that it must exceed
    real inter-host clock drift and stay well under the one-hour offset that is
    the smallest mistake it must catch.

    **What a refused caller should do.**  Omit ``recorded_at`` and let
    :func:`seal_event` stamp it, which is correct by construction.  A writer that
    genuinely wants to record its own wall clock carries its real offset —
    ``2026-07-28T22:55:10+02:00`` — which :data:`RFC3339_PATTERN` admits and
    :func:`_instant` compares as the same moment as the ``Z`` form.  What is
    never legal is the wall clock *labelled* ``Z``.  A host whose clock is
    genuinely wrong is refused rather than allowed to poison the frontier, and
    that is the intent: the reason names both instants so the operator can see
    at a glance that the machine, not the request, is what needs fixing.

    **This check is write-time only, and it cannot be retroactive.**  An event's
    digest covers its ``recorded_at``, so the stamps already recorded are part of
    the identity of every event below them and can never be re-judged without
    minting different events and orphaning the chain.  It is therefore absent
    from :func:`validate_envelope`, :func:`build_graph`, :func:`load_graph` and
    every projection handler, exactly as its sibling is: the skewed events on
    this ledger stay valid, replayable and untouched, and the check only ever
    decides whether a *new* event may join them.
    """

    latest = _latest_parent(event, candidate_parents)
    host_now = utc_now()
    ceiling = _instant(host_now) + RECORDED_AT_FUTURE_TOLERANCE
    if latest is not None:
        # Inheriting the frontier is allowed; exceeding it is not.  `max` is what
        # keeps the recovery route open without widening the skew by a second.
        ceiling = max(ceiling, _instant(latest["recorded_at"]))
    # Not strict-greater against the host clock: a stamp equal to `utc_now()` to
    # the second is the ordinary case, and the tolerance means equality is never
    # the boundary being tested here anyway.
    if _instant(event["recorded_at"]) > ceiling:
        raise _error(
            "RECORDED_AT_AHEAD_OF_WRITER_CLOCK:"
            + f"{event['recorded_at']}:{host_now}:"
            + f"{int(RECORDED_AT_FUTURE_TOLERANCE.total_seconds())}"
        )


def _require_recorded_at_not_before_parents(
    event: dict[str, Any], candidate_parents: Iterable[dict[str, Any]]
) -> None:
    """Refuse a write whose timestamp would contradict its own parent chain.

    ``validate_envelope`` checks ``recorded_at`` for RFC3339 *shape* and nothing
    else, so an event could be stamped before the event it descends from.  Three
    such inversions already exist on this repository's ledger; reading it in
    timestamp order reconstructs a false history, which is exactly how they were
    found.  Only a **strict** inversion is refused — two events of the same
    second are ordinary, and the parent chain, not the clock, is the ordering
    authority.

    **This check is write-time only.**  It is deliberately absent from
    :func:`validate_envelope`, :func:`build_graph`, :func:`load_graph` and every
    projection handler: the inversions already recorded are immutable, and a
    load-time check would make this repository's own graph invalid and every
    historical event unreplayable.

    **Why a caller-supplied ``recorded_at`` is still accepted.**  Two callers
    legitimately need it: an operator hand-authoring an event for the ``append``
    CLI, and :func:`write_unchecked_event`, which models an event file another
    worktree created.  Refusing the field outright would also remove the only
    remedy available when the *parent* is the one stamped wrongly.  That case is
    real here: this ledger's hand-authored events were written in local
    wall-clock time labelled ``Z`` — against the convention :func:`utc_now`
    states — so its head sat ~1h50m ahead of true UTC, and :func:`seal_event`'s
    ``utc_now()`` default was refused for exactly that long.  Because equality is
    accepted, a writer blocked that way can restate ``recorded_at`` as exactly
    the parent's value — the minimal honest restatement, which does not extend
    the skew — and the error below names that parent and both timestamps so the
    skew is legible without reading the ledger.

    **What to do when you meet a head stamped in the future.**  The outage was
    1h50m long because nobody had written this down, so:

    1. Do not wait for the wall clock, and do not repair the parent.  An event's
       digest is its identity, so restamping one mints a different event and
       orphans everything below it.  Three inversions are already on this ledger
       and they stay there.
    2. Restate the parent's own ``recorded_at`` as yours.  Equality is accepted,
       so this is always legal and never widens the skew.  **Every** writer can
       do it: the four ingresses in :mod:`lineage.ingress` take a ``recorded_at``
       argument, threaded from the CLI request, and every command taking a whole
       ``--event`` document carries the field directly.
    3. Read the pair you need for step 2 straight out of the refusal, which is
       ``RECORDED_AT_PRECEDES_PARENT:{yours}:{parent event_id}:{parent stamp}``.
       That is the whole reason it names them.
    4. Then find who wrote the future stamp, because your restatement carries it
       forward.  A stamp ahead of ``utc_now()`` is a data defect in the event
       carrying it, never in the check that reported it.

    Step 4 is now also enforced going forward:
    :func:`_require_recorded_at_not_ahead_of_writer_clock` runs beside this check
    at every write site and refuses a stamp that is ahead of the writing host's
    own clock without being inherited from a parent, so a *new* future-stamped
    head cannot be created the way this ledger's were.  The two are separate
    functions because they answer separate questions — this one asks whether the
    stamp contradicts the chain, that one whether it contradicts the writer.

    Refusing rather than warning is what makes step 1 hold: an unconditional
    refusal means no route can *add* an inversion, so the three on this ledger
    stay the only three.  Every one of them arrived through the hand-authored
    path that keeps its escape, which is the trade being made here.
    """

    latest = _latest_parent(event, candidate_parents)
    if latest is None:
        return
    if _instant(event["recorded_at"]) < _instant(latest["recorded_at"]):
        raise _error(
            "RECORDED_AT_PRECEDES_PARENT:"
            + f"{event['recorded_at']}:{latest['event_id']}:{latest['recorded_at']}"
        )


def events_path(root: Path | str) -> Path:
    return Path(root) / EVENTS_DIRECTORY


def event_filename(event_digest: str) -> str:
    """Use a Windows-safe filename while retaining the full digest in JSON."""

    return event_digest.removeprefix("sha256:") + ".json"


def _matches_event_filename(path: Path, event_digest: str) -> bool:
    # Accept the original colon-containing form when reading a Unix-created
    # ledger, but only write the portable hexadecimal form going forward.
    return path.stem in {event_digest, event_digest.removeprefix("sha256:")}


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
class Graph(ProjectionHandlers):
    """Materialized view of the immutable event graph."""

    events: dict[str, dict[str, Any]]
    topological_order: list[str]
    heads: tuple[str, ...]
    project: dict[str, str] | None = None
    repositories: dict[str, dict[str, Any]] = field(default_factory=dict)
    runs: dict[str, dict[str, Any]] = field(default_factory=dict)
    artifacts: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Artifact registrations are immutable.  A later correction may replace
    # only the locator used to retrieve their already-finalized bytes, so the
    # original and effective bindings live beside (never inside) the artifact.
    artifact_bindings: dict[str, dict[str, Any]] = field(default_factory=dict)
    cases: dict[str, dict[str, Any]] = field(default_factory=dict)
    observations: dict[str, dict[str, Any]] = field(default_factory=dict)
    review_projections: dict[tuple[str, str], dict[str, Any]] = field(
        default_factory=dict
    )
    # A merged report is a presentation layer over source observations.  It
    # must retain those source rows without manufacturing a new observation or
    # changing any case relationship/state.
    merge_projections: dict[tuple[str, str], dict[str, Any]] = field(
        default_factory=dict
    )
    attempts: dict[str, dict[str, Any]] = field(default_factory=dict)
    current_refs: dict[tuple[str, str], dict[str, Any]] = field(default_factory=dict)
    # A code-head projection belongs to an event frontier, not to the graph as
    # a whole. Keeping one snapshot per event lets independently-created
    # worktree branches remain valid until reconciliation joins them.
    event_ref_snapshots: dict[str, dict[tuple[str, str], dict[str, Any]]] = field(
        default_factory=dict
    )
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
    # This belongs to the materialized projection, not to the module.  A fresh
    # ``load_graph`` receives a fresh index and closure cache, so no caller can
    # observe reachability from an older replay.
    carried_head_index: CarriedHeadIndex = field(default_factory=CarriedHeadIndex)

    def _record_head_move(
        self,
        operation: str,
        previous: list[dict[str, Any]],
        target: list[dict[str, Any]],
    ) -> None:
        """Apply one movement to the public log and its private reverse index."""

        self.head_moves.append({"operation": operation, "from": previous, "to": target})
        self.carried_head_index.add(operation, previous, target)

    def _rebuild_carried_head_index(self) -> None:
        """Rebuild the private index after a branch clone or reconciliation."""

        index = CarriedHeadIndex()
        for move in self.head_moves:
            operation = move.get("operation")
            previous = move.get("from")
            target = move.get("to")
            if (
                isinstance(operation, str)
                and isinstance(previous, list)
                and isinstance(target, list)
            ):
                index.add(operation, previous, target)
        self.carried_head_index = index

    def heads_carried_into(
        self, verified_ref_set: list[dict[str, Any]]
    ) -> list[list[dict[str, Any]]]:
        """Reuse this replay's reverse index for a carried-forward query."""

        return self.carried_head_index.carried_into(verified_ref_set)

    def ref_set_is_current_or_carried_forward(
        self, ref_set: list[dict[str, Any]]
    ) -> bool:
        """Graph-local equivalent of the public schema helper without rescans."""

        if ref_set_matches_current(ref_set, self.current_refs):
            return True
        return any(
            ref_sets_equal(ref_set, state)
            for state in self.heads_carried_into(list(self.current_refs.values()))
        )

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

    def _initialize_artifact_binding(
        self, artifact_payload: dict[str, Any], *, label: str
    ) -> None:
        """Record an artifact's immutable original binding exactly once.

        ``document_ref_set`` was introduced after historical events already
        existed.  Keeping whether it was explicit lets the linter preserve the
        former truthful worktree-only result for those legacy registrations,
        while every post-cutover or corrected binding is read at its revision.
        """

        from .artifact_binding import initial_artifact_binding

        artifact_id = require_id(artifact_payload.get("artifact_id"), label)
        if artifact_id in self.artifact_bindings:
            raise _error(f"DUPLICATE_ID:artifact_binding:{artifact_id}")
        self.artifact_bindings[artifact_id] = initial_artifact_binding(
            self._artifact(artifact_id),
            document_ref_set_explicit="document_ref_set" in artifact_payload,
        )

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

    def _require_registered_ref_set(
        self, ref_set: list[dict[str, Any]], label: str
    ) -> None:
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
                revision_key(registered_ref)
                for registered_ref in repository["initial_ref_set"]
            }
            if revision_key(ref) not in components:
                raise _error(
                    "MISSING_REF:registered_component:"
                    + ref["repo_id"]
                    + ":"
                    + ref["component"]
                )

    def _require_scope_for_ref_set(
        self, ref_set: list[dict[str, Any]], label: str
    ) -> None:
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
            self._initialize_artifact_binding(payload, label="artifact.artifact_id")
        elif event_type == "review_ingested":
            self._apply_review_ingested(payload)
            artifact_payload = payload.get("artifact")
            if not isinstance(artifact_payload, dict):
                raise _error("MISSING_REF:review_ingested.artifact")
            self._initialize_artifact_binding(
                artifact_payload, label="review_ingested.artifact.artifact_id"
            )
        elif event_type == "findings_observed":
            self._apply_findings_observed(payload)
        elif event_type == "review_merged":
            self._apply_review_merged(payload)
            artifact_payload = payload.get("artifact")
            if not isinstance(artifact_payload, dict):
                raise _error("MISSING_REF:review_merged.artifact")
            self._initialize_artifact_binding(
                artifact_payload, label="review_merged.artifact.artifact_id"
            )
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
        elif event_type == "artifact_bindings_corrected":
            from .artifact_binding import apply_artifact_binding_corrections

            apply_artifact_binding_corrections(self, payload)
        else:
            raise _error(f"UNKNOWN_EVENT:{event_type}")

    def _validate_single_head_recovery(
        self, payload: dict[str, Any], result: list[dict[str, Any]]
    ) -> None:
        """Validate a repair receipt after only one formerly competing head survives.

        We cannot reconstruct a missing event by guessing it, and we never
        mutate the surviving event.  Instead the recovery event remains a
        normal CAS append over the one observable parent and carries immutable
        provenance for the lost head(s).  The result ref is deliberately
        required to equal the surviving snapshot, so recovery cannot be used
        as a disguised integration or state rewrite.
        """

        if (
            len(self.active_parent_ref_snapshots) != 1
            or len(self.active_parent_event_ids) != 1
        ):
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
            event_digest = validate_digest(
                item.get("event_digest"), "single_head_recovery.event_digest"
            )
            ref_set = validate_ref_set(
                item.get("ref_set"), "single_head_recovery.ref_set"
            )
            self._require_registered_ref_set(ref_set, "single_head_recovery.ref_set")
            availability = require_string(
                item.get("availability"), "single_head_recovery.availability"
            )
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
        validate_digest(
            payload.get("recovery_proof_digest"),
            "single_head_recovery.recovery_proof_digest",
        )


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
        if (
            component in {".", ".."}
            or component.startswith(("/", "./"))
            or any(part in {"", ".", ".."} for part in component.split("/"))
        ):
            raise _error(f"INVALID_COMPONENT:scope[{index}].component")
        normalized.append({"repo_id": repo_id, "component": component})
    if len({(item["repo_id"], item["component"]) for item in normalized}) != len(
        normalized
    ):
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
    normalized_expected = [
        require_id(parent, "expected_graph_heads") for parent in expected
    ]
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
        normalized["event_digest"] = require_immutable_ref(
            digest, "event_digest", kind="content"
        )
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
    normalized["event_digest"] = sha256(
        {key: value for key, value in normalized.items() if key != "event_digest"}
    )
    return normalized


def _topological_order(
    events: dict[str, dict[str, Any]],
) -> tuple[list[str], tuple[str, ...]]:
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
    heads = tuple(
        sorted(event_id for event_id, values in children.items() if not values)
    )
    return order, heads


@dataclass
class _RelationValidationBudget:
    """The bounded work available to one relation-graph validation boundary."""

    remaining: int

    def consume(self, label: str, units: int) -> None:
        if units > self.remaining:
            raise _error(f"GRAPH_VALIDATION_BUDGET_EXHAUSTED:{label}")
        self.remaining -= units


def _assert_acyclic(
    edges: dict[str, set[str]], label: str, work_budget: _RelationValidationBudget
) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    # Reserve every key before sorting it, so the deterministic root traversal
    # cannot do unbounded work before the budget can refuse the candidate.
    work_budget.consume(label, len(edges))

    for node in sorted(edges):
        if node in visited:
            continue
        stack: list[tuple[str, bool]] = [(node, False)]
        while stack:
            current, leaving = stack.pop()
            if leaving:
                visiting.remove(current)
                visited.add(current)
                continue
            if current in visiting:
                raise _error(f"GRAPH_CYCLE:{label}")
            if current in visited:
                continue

            visiting.add(current)
            stack.append((current, True))
            targets = edges.get(current, set())
            # Reserve every edge before sorting its targets for the same reason
            # as the root keys above. Reverse push order preserves ascending DFS.
            work_budget.consume(label, len(targets))
            for target in sorted(targets, reverse=True):
                if target in visiting:
                    raise _error(f"GRAPH_CYCLE:{label}")
                if target not in visited:
                    stack.append((target, False))


def _validate_relation_graphs_acyclic(
    case_edges: dict[str, set[str]], artifact_edges: dict[str, set[str]]
) -> None:
    """Validate both relation maps with one explicit, bounded work budget."""

    work_budget = _RelationValidationBudget(RELATION_GRAPH_VALIDATION_WORK_BUDGET)
    _assert_acyclic(case_edges, "case", work_budget)
    _assert_acyclic(artifact_edges, "artifact", work_budget)


def _clone_projection(
    source: Graph,
    *,
    events: dict[str, dict[str, Any]],
    order: list[str],
    heads: tuple[str, ...],
) -> Graph:
    """Clone materialized state without treating sibling events as ancestors.

    ``event_ref_snapshots`` is assembled once after replay.  It is a read-only
    index of every event's code head, not input to applying a child, so copying
    its growing map here would turn a genuine branch copy into work proportional
    to every earlier event.
    """

    cloned = Graph(
        events=events,
        topological_order=order,
        heads=heads,
        project=copy.deepcopy(source.project),
        repositories=copy.deepcopy(source.repositories),
        runs=copy.deepcopy(source.runs),
        artifacts=copy.deepcopy(source.artifacts),
        artifact_bindings=copy.deepcopy(source.artifact_bindings),
        cases=copy.deepcopy(source.cases),
        observations=copy.deepcopy(source.observations),
        review_projections=copy.deepcopy(source.review_projections),
        merge_projections=copy.deepcopy(source.merge_projections),
        attempts=copy.deepcopy(source.attempts),
        current_refs=copy.deepcopy(source.current_refs),
        event_ref_snapshots={},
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
    # The reverse index is a derived cache.  Rebuilding it from this clone's
    # own head movements avoids mutable cache sharing between sibling branches.
    cloned._rebuild_carried_head_index()
    return cloned


# Entity dicts are keyed by a plain id (runs, artifacts, observations) or by a
# ``(artifact_id, producer_key)`` pair (the two projection maps). This merge only
# ever compares and copies whole records, so it is genuinely generic over the
# key; naming it ``str`` claimed something the projection callers disprove.
def _merge_unique_records[RecordKey](
    target: dict[RecordKey, dict[str, Any]],
    incoming: dict[RecordKey, dict[str, Any]],
    label: str,
) -> None:
    for record_id, record in incoming.items():
        existing = target.get(record_id)
        if existing is None:
            target[record_id] = copy.deepcopy(record)
        elif existing != record:
            raise _error(f"PARALLEL_ENTITY_CONFLICT:{label}:{record_id}")


def _merge_artifact_bindings(target: Graph, incoming: Graph) -> None:
    """Join binding projections without selecting a concurrent correction.

    A correction changes only retrieval metadata, but selecting one of two
    incompatible branch-local corrections would still silently change what
    bytes a later reader regards as effective.  Keep the first materialized
    state solely to finish the reconciliation projection and mark the graph
    ambiguous until an explicit, later correction names that binding.
    """

    for artifact_id, incoming_binding in incoming.artifact_bindings.items():
        existing = target.artifact_bindings.get(artifact_id)
        if existing is None:
            target.artifact_bindings[artifact_id] = copy.deepcopy(incoming_binding)
            continue
        if existing != incoming_binding:
            conflict = f"PARALLEL_ARTIFACT_BINDING_CONFLICT:{artifact_id}"
            if conflict not in target.errors:
                target.errors.append(conflict)


def _merge_case_state(target: Graph, incoming: Graph) -> None:
    for case_id, incoming_case in incoming.cases.items():
        existing = target.cases.get(case_id)
        if existing is None:
            target.cases[case_id] = copy.deepcopy(incoming_case)
            continue
        immutable_fields = {"fingerprint", "title", "history_incomplete", "legacy_root"}
        if any(
            existing[field_name] != incoming_case[field_name]
            for field_name in immutable_fields
        ):
            raise _error(f"PARALLEL_ENTITY_CONFLICT:case:{case_id}")
        for field_name in ("observations", "attempts"):
            existing[field_name] = list(
                dict.fromkeys([*existing[field_name], *incoming_case[field_name]])
            )
        known_verifications = {
            canonical_json(record) for record in existing["verification_records"]
        }
        for record in incoming_case["verification_records"]:
            if canonical_json(record) not in known_verifications:
                existing["verification_records"].append(copy.deepcopy(record))
                known_verifications.add(canonical_json(record))
        for field_name in (
            "outcome",
            "work_state",
            "evidence_state",
            "integration_state",
            "release_state",
        ):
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
        if any(
            existing[field_name] != incoming_attempt[field_name]
            for field_name in immutable_fields
        ):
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
            if not any(
                ref_sets_equal(ref_set, existing_ref_set)
                for existing_ref_set in existing["integrated_ref_sets"]
            ):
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
                raise _error(
                    f"PARALLEL_ENTITY_CONFLICT:repository_component:{repo_id}:{ref['component']}"
                )
            by_component[key] = copy.deepcopy(ref)
        existing["initial_ref_set"] = sorted(by_component.values(), key=revision_key)


def _merge_parent_projections(
    parents: tuple[Graph, ...],
    *,
    events: dict[str, dict[str, Any]],
    order: list[str],
    heads: tuple[str, ...],
) -> Graph:
    """Join independent parent projections for an explicit reconciliation event."""

    if len(parents) < 2:
        raise _error("RECONCILIATION_REQUIRES_PARALLEL_EVENT_HEADS")
    merged = _clone_projection(parents[0], events=events, order=order, heads=heads)
    for parent in parents[1:]:
        if (
            merged.project != parent.project
            or merged.project_registered != parent.project_registered
        ):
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
        _merge_artifact_bindings(merged, parent)
        _merge_unique_records(merged.observations, parent.observations, "observation")
        _merge_unique_records(
            merged.review_projections, parent.review_projections, "review_projection"
        )
        _merge_unique_records(
            merged.merge_projections, parent.merge_projections, "merge_projection"
        )
        _merge_case_state(merged, parent)
        _merge_attempt_state(merged, parent)
        for source, targets in parent.case_edges.items():
            merged.case_edges.setdefault(source, set()).update(targets)
        for source, targets in parent.artifact_edges.items():
            merged.artifact_edges.setdefault(source, set()).update(targets)
        merged.errors.extend(
            error for error in parent.errors if error not in merged.errors
        )
        for key, options in parent.state_conflict_options.items():
            merged.state_conflict_options.setdefault(key, set()).update(options)
    # The reconciliation handler validates all parent head snapshots and writes
    # its exact result, so no branch gets to win merely by event sort order.
    merged.current_refs = {}
    merged._rebuild_carried_head_index()
    return merged


def build_graph(events: Iterable[dict[str, Any]]) -> Graph:
    """Build one projection with signatures interned only for this replay."""

    with replay_ref_signatures():
        return _build_graph(events)


def _build_graph(events: Iterable[dict[str, Any]]) -> Graph:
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
    remaining_children = dict.fromkeys(indexed, 0)
    for event in indexed.values():
        for parent_id in event["parents"]:
            remaining_children[parent_id] += 1
    states: dict[str, Graph] = {}
    ref_snapshots: dict[str, dict[tuple[str, str], dict[str, Any]]] = {}
    for event_id in order:
        event = indexed[event_id]
        parent_ids = tuple(event["parents"])
        if not parent_ids:
            graph = Graph(events=indexed, topological_order=order, heads=heads)
            parent_snapshots: tuple[dict[tuple[str, str], dict[str, Any]], ...] = ()
        else:
            parent_states = tuple(states[parent_id] for parent_id in parent_ids)
            parent_snapshots = tuple(
                copy.deepcopy(ref_snapshots[parent_id]) for parent_id in parent_ids
            )
            if len(parent_states) == 1:
                parent_id = parent_ids[0]
                if remaining_children[parent_id] == 1:
                    # A sole child consumes its parent projection.  No later
                    # event can name the parent directly, and its code-head
                    # snapshot is already retained separately above.
                    graph = states.pop(parent_id)
                else:
                    graph = _clone_projection(
                        parent_states[0], events=indexed, order=order, heads=heads
                    )
            elif event["event_type"] == "reconciliation_recorded":
                graph = _merge_parent_projections(
                    parent_states, events=indexed, order=order, heads=heads
                )
            else:
                raise _error("MULTI_PARENT_REQUIRES_RECONCILIATION")
            for parent_id in parent_ids:
                remaining_children[parent_id] -= 1
                if remaining_children[parent_id] == 0:
                    states.pop(parent_id, None)
        graph.active_parent_ref_snapshots = parent_snapshots
        graph.active_parent_event_ids = parent_ids
        graph.apply(event)
        ref_snapshots[event_id] = copy.deepcopy(graph.current_refs)
        states[event_id] = graph
    if len(heads) == 1:
        graph = states[heads[0]]
    else:
        # There is intentionally no synthesized projection of concurrent
        # semantic state. The event files remain visible, while read-only graph
        # checks report `ambiguous` until an explicit reconciliation is appended.
        graph = states[heads[0]]
        graph.errors.append("PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION")
        graph.current_refs = {}
    graph.event_ref_snapshots = ref_snapshots
    graph.active_parent_ref_snapshots = ()
    graph.active_parent_event_ids = ()
    graph.active_event_id = None
    _validate_relation_graphs_acyclic(graph.case_edges, graph.artifact_edges)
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
            text = path.read_text(encoding="utf-8")
            raw = json.loads(text)
        except (OSError, json.JSONDecodeError) as exc:
            raise LedgerError(f"UNREADABLE_EVENT:{path.name}") from exc
        event = validate_envelope(raw)
        if not _matches_event_filename(path, event["event_digest"]):
            raise LedgerError(f"EVENT_FILENAME_DIGEST_MISMATCH:{path.name}")
        events.append(event)
    return events


def initialization_transaction_path(root: Path | str) -> Path:
    return events_path(root).parent / INITIALIZATION_TRANSACTION_FILE


def verification_batch_transaction_path(root: Path | str) -> Path:
    """Return the recovery journal for the sole multi-event V4 transaction."""

    # Like the initialization journal, this lives beside the event directory:
    # it must survive a partial write and must be visible to every reader
    # before that reader can project incomplete verification evidence.
    return events_path(root).parent / VERIFICATION_BATCH_TRANSACTION_FILE


def _raise_if_verification_batch_pending(root: Path | str) -> None:
    if verification_batch_transaction_path(root).exists():
        raise LedgerError("VERIFICATION_BATCH_RECOVERY_REQUIRED")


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

    body = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    temporary = (
        path.parent
        / f".{path.name}.{os.getpid()}.{hashlib.sha256(body).hexdigest()[:12]}.tmp"
    )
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
        _fsync_directory(path.parent)
    except OSError as exc:
        # The target directory itself may be the thing that is unusable.
        # Cleanup failure must not replace the caller's structured error.
        with contextlib.suppress(OSError):
            temporary.unlink(missing_ok=True)
        raise LedgerError(error) from exc


def _fsync_directory(path: Path) -> None:
    """Persist directory entries before their recovery descriptor disappears."""

    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _read_initialization_transaction(root: Path | str) -> list[dict[str, Any]] | None:
    path = initialization_transaction_path(root)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LedgerError("INITIALIZATION_JOURNAL_UNREADABLE") from exc
    if (
        not isinstance(raw, dict)
        or raw.get("schema") != "review-lineage/v4-initialization"
    ):
        raise LedgerError("INITIALIZATION_JOURNAL_INVALID")
    raw_events = raw.get("events")
    if not isinstance(raw_events, list) or len(raw_events) not in {2, 3}:
        raise LedgerError("INITIALIZATION_JOURNAL_INVALID")
    expected_digest = sha256({"schema": raw["schema"], "events": raw_events})
    if raw.get("digest") != expected_digest:
        raise LedgerError("INITIALIZATION_JOURNAL_DIGEST_MISMATCH")
    try:
        events = [validate_envelope(event) for event in raw_events]
        if [event["event_type"] for event in events] != INITIALIZATION_BATCH_TYPES[
            : len(events)
        ]:
            raise GraphError("INITIALIZATION_JOURNAL_INVALID")
        if events[0]["parents"]:
            raise GraphError("INITIALIZATION_JOURNAL_INVALID")
        for parent, child in zip(events, events[1:], strict=False):
            if child["parents"] != [parent["event_id"]]:
                raise GraphError("INITIALIZATION_JOURNAL_INVALID")
        build_graph(events)
    except GraphError as exc:
        raise LedgerError(f"INITIALIZATION_JOURNAL_INVALID:{exc}") from exc
    return events


def _raise_if_initialization_pending(root: Path | str) -> None:
    """Refuse all ordinary writers while genesis recovery remains durable."""

    if _read_initialization_transaction(root) is not None:
        raise LedgerError("LEDGER_INITIALIZATION_RECOVERY_REQUIRED")


def _ledger_has_event_files(root: Path | str) -> bool:
    if _sidecar_is_active(root):
        return True
    directory = events_path(root)
    return directory.exists() and any(
        path.is_file() for path in directory.glob("*.json")
    )


def _sidecar_is_active(root: Path | str) -> bool:
    """Whether ``root`` has crossed to the Git-ref ledger.

    Legacy fixtures and repositories remain readable until their explicit
    migration publishes a sidecar transaction.  Once either a transaction ref
    or the tracked cutover marker exists, a missing/broken sidecar is an
    authority failure, never a reason to fall back to mutable worktree files.
    """

    # The legacy graph engine is intentionally usable in filesystem-only test
    # fixtures and detached import tools.  There cannot be a Git-ref sidecar
    # there. Resolve the canonical storage plane instead of inferring it from
    # a root-local `.git` marker, which is absent below a repository root and
    # is a gitfile rather than a directory in a linked worktree.
    try:
        plane = repository_plane(root)
    except SidecarError as exc:
        raise LedgerError(str(exc)) from exc
    if plane is None:
        return False
    try:
        status = sidecar_status(root)
    except SidecarError as exc:
        # A Git-root may have an unreadable transaction namespace even when no
        # marker has landed yet.  Falling back to legacy files in that state
        # would create a second authority plane and let a writer hide the
        # failure by reinitialising it.
        raise LedgerError(str(exc)) from exc
    if status.mode == "cutover-broken":
        raise LedgerError("SIDECAR_CUTOVER_MISSING")
    if status.mode == "cutover-pending":
        raise LedgerError("SIDECAR_CUTOVER_MARKER_REQUIRED")
    return status.mode == "sidecar"


def _load_authoritative_events(root: Path | str) -> list[dict[str, Any]]:
    """Read exactly one storage plane; a cutover never merges two histories."""

    if _sidecar_is_active(root):
        try:
            return load_sidecar_events(root)
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
    return _load_event_files(events_path(root))


@contextlib.contextmanager
def _sidecar_lock(root: Path | str) -> Iterator[None]:
    """Serialize local writers in Git metadata, never in the target worktree."""

    try:
        lock_path = git_common_dir(root) / "review-lineage-v4.append.lock"
        lock_path.touch(exist_ok=True)
        with lock_path.open("a+") as lock:
            _acquire_local_lock(lock)
            try:
                yield
            finally:
                _release_local_lock(lock)
    except SidecarError as exc:
        raise LedgerError(str(exc)) from exc


def load_graph(root: Path | str) -> Graph:
    if _sidecar_is_active(root):
        return build_graph(_load_authoritative_events(root))
    _raise_if_verification_batch_pending(root)
    _raise_if_initialization_pending(root)
    events = _load_authoritative_events(root)
    return build_graph(events)


def graph_heads(root: Path | str) -> tuple[str, ...]:
    # Only an actually absent ledger is GENESIS.  Corruption, unreadable event
    # files and an interrupted initialization are unavailable states, never a
    # license to append a competing root.
    if _sidecar_is_active(root):
        return load_graph(root).heads
    _raise_if_verification_batch_pending(root)
    if (
        not _ledger_has_event_files(root)
        and _read_initialization_transaction(root) is None
    ):
        return (GENESIS,)
    return load_graph(root).heads


def _write_event_file(directory: Path, event: dict[str, Any]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / event_filename(event["event_digest"])
    body = (
        json.dumps(event, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    try:
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise GraphError("EVENT_ALREADY_EXISTS") from exc
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        # A durable file body alone is insufficient: the directory entry is
        # what makes the event discoverable after power loss.  Every writer,
        # including initialization and verification-batch recovery, uses this
        # one primitive, so this closes the same window everywhere.
        _fsync_directory(directory)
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


def _apply_candidate_to_authoritative_projection(
    graph: Graph,
    existing_events: list[dict[str, Any]],
    sealed: dict[str, Any],
) -> None:
    """Validate one child against the replay already held by the CAS lock.

    The usual writer shape has exactly one head.  Re-applying that one child to
    the in-memory projection retains every handler check while avoiding a
    second full replay under the lock.  A true multi-head reconciliation is a
    distinct semantic shape; it still uses ``build_graph`` because its parent
    projections are intentionally not synthesized on a read-only graph.
    """

    if len(graph.heads) != 1:
        build_graph([*existing_events, sealed])
        return
    if sealed["event_id"] in graph.events:
        raise _error(f"DUPLICATE_ID:event:{sealed['event_id']}")
    parent = graph.heads[0]
    if sealed["parents"] != [parent]:
        raise _error("CAS_PARENT_MISMATCH")
    graph.events[sealed["event_id"]] = sealed
    graph.topological_order.append(sealed["event_id"])
    graph.heads = (sealed["event_id"],)
    graph.active_parent_ref_snapshots = (copy.deepcopy(graph.current_refs),)
    graph.active_parent_event_ids = (parent,)
    try:
        graph.apply(sealed)
        _validate_relation_graphs_acyclic(graph.case_edges, graph.artifact_edges)
    finally:
        graph.active_parent_ref_snapshots = ()
        graph.active_parent_event_ids = ()
        graph.active_event_id = None


def _append_event(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    *,
    authority_check: Callable[[Graph, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Atomically append one event through one authoritative locked projection.

    The projection used for CAS is also the one that validates timestamps,
    authority bytes and the candidate.  Ordinary one-head appends therefore do
    not replay the complete ledger a second time while holding the local lock.
    A remote worktree can still create a divergent event branch before Git
    merges its event file; that state remains explicit and requires its normal
    reconciliation event.
    """

    if _sidecar_is_active(root):
        return _append_sidecar_event(
            root,
            event,
            expected_heads,
            authority_check=authority_check,
        )

    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory.parent / LOCK_FILE
    lock_path.touch(exist_ok=True)
    with lock_path.open("a+") as lock:
        _acquire_local_lock(lock)
        try:
            _raise_if_verification_batch_pending(root)
            _raise_if_initialization_pending(root)
            with replay_ref_signatures():
                existing_events = (
                    _load_event_files(directory)
                    if _ledger_has_event_files(root)
                    else []
                )
                graph = build_graph(existing_events) if existing_events else None
                actual_heads = graph.heads if graph is not None else (GENESIS,)
                normalized_expected = normalize_heads(expected_heads)
                if not normalized_expected:
                    normalized_expected = (
                        (GENESIS,) if actual_heads == (GENESIS,) else ()
                    )
                if normalized_expected != actual_heads:
                    raise StaleGraphHead(
                        "STALE_GRAPH_HEAD:expected="
                        + ",".join(normalized_expected)
                        + ";actual="
                        + ",".join(actual_heads)
                    )
                sealed = seal_event(event, actual_heads)
                # The parents are already in hand for the CAS check, so
                # both clock comparisons cost nothing extra and happen
                # before any file is created.
                _require_recorded_at_not_before_parents(sealed, existing_events)
                _require_recorded_at_not_ahead_of_writer_clock(sealed, existing_events)
                if graph is not None and authority_check is not None:
                    authority_check(graph, sealed)
                if graph is None:
                    build_graph([sealed])
                else:
                    _apply_candidate_to_authoritative_projection(
                        graph, existing_events, sealed
                    )
                _write_event_file(directory, sealed)
                return sealed
        finally:
            _release_local_lock(lock)


def _append_sidecar_event(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    *,
    authority_check: Callable[[Graph, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Append one event through an immutable Git-sidecar transaction.

    The validation path deliberately mirrors the legacy writer: publication is
    different, not the graph authority.  The local lock lives in the Git common
    directory, and the final transaction-ref publication never changes the
    checkout, index, or source ``HEAD``.
    """

    with _sidecar_lock(root), replay_ref_signatures():
        existing_events = _load_authoritative_events(root)
        graph = build_graph(existing_events)
        actual_heads = graph.heads
        normalized_expected = normalize_heads(expected_heads)
        if not normalized_expected or normalized_expected != actual_heads:
            raise StaleGraphHead(
                "STALE_GRAPH_HEAD:expected="
                + ",".join(normalized_expected)
                + ";actual="
                + ",".join(actual_heads)
            )
        sealed = seal_event(event, actual_heads)
        _require_recorded_at_not_before_parents(sealed, existing_events)
        _require_recorded_at_not_ahead_of_writer_clock(sealed, existing_events)
        if authority_check is not None:
            authority_check(graph, sealed)
        _apply_candidate_to_authoritative_projection(graph, existing_events, sealed)
        try:
            publish_sidecar_events(root, [sealed])
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
        return sealed


def append_event(
    root: Path | str, event: dict[str, Any], expected_heads: Iterable[str] | str | None
) -> dict[str, Any]:
    """Append a V4 event through the shared in-process CAS writer.

    **Package-internal.**  This function is the one place a sealed event reaches
    the ledger, and every dedicated writer below delegates to it.  It is
    deliberately *not* the authority boundary, which is why it is no longer
    exported from ``lineage/__init__.py``: the public writer is
    :func:`append_lifecycle_event`, the one that carries the whole
    :data:`PROVENANCE_EVENT_WRITERS` refusal set and the one the ``append`` CLI
    command routes to.  Exporting a half-guarded writer beside it meant a new
    caller reaching for the obvious public name bypassed the boundary silently.

    The two modules that may still reach this layer are this one — the dedicated
    writers below run the check the graph cannot run for itself immediately
    before the append — and :mod:`lineage.ingress`, which is the dedicated
    writer for ``review_ingested``, ``findings_observed`` and ``review_merged``.
    :func:`write_unchecked_event` sits beside it for tests that must model a
    divergent worktree branch.  ``tests/test_lineage_v4_hardening.py`` asserts
    that containment, so a third in-tree caller fails rather than appearing.

    The three refusals kept here are the verification closure,
    ``pipeline_settlement`` and an artifact-binding correction.  Each advances
    authority from information the graph cannot independently inspect: the
    first must enter through :func:`append_verification_batch`, the second
    through an atomic document finalizer with a prepared Git intent, and the
    third through a raw-byte check at the replacement document revision.
    Keeping the checks at this lowest production writer means an in-package
    caller cannot bypass them by skipping :func:`append_lifecycle_event`.  This
    is a workflow authority boundary, not a claim that an untrusted actor with
    arbitrary repository write access cannot alter local source files.
    """

    if isinstance(event, dict) and event.get("event_type") == "verification_recorded":
        raise _error("VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER")
    if _is_pipeline_settlement_event(event):
        raise _error("PIPELINE_SETTLEMENT_REQUIRES_DEDICATED_WRITER")
    if _is_artifact_binding_correction_event(event):
        raise _error("ARTIFACT_BINDING_CORRECTION_REQUIRES_DEDICATED_WRITER")
    return _append_event(root, event, expected_heads)


# ``attempt_started`` and ``integration_recorded`` left this table in the lean
# cutover: the guide-bound attempt header and the integration receipt were the
# outside things their dedicated writers existed to check, and both died with
# the manifest era.  Each is an ordinary lifecycle record now — everything it
# asserts is validated by ``Graph.apply`` against events already admitted.
PROVENANCE_EVENT_WRITERS: dict[str, str] = {
    "project_registered": "ingest-review",
    "repository_registered": "ingest-review",
    "artifact_registered": "register-artifact",
    "review_ingested": "ingest-review",
    "findings_observed": "ingest-findings",
    "review_merged": "ingest-merged-review",
    "verification_recorded": "impl-verify-batch",
    "artifact_bindings_corrected": "correct-artifact-binding",
}


def _is_pipeline_settlement_event(event: Any) -> bool:
    """Whether an integration draft claims the protected document settlement."""

    return (
        isinstance(event, dict)
        and event.get("event_type") == "integration_recorded"
        and isinstance(event.get("payload"), dict)
        and event["payload"].get("operation") == "pipeline_settlement"
    )


def _is_artifact_binding_correction_event(event: Any) -> bool:
    """Whether an event claims a byte-verified binding correction relation."""

    return (
        isinstance(event, dict)
        and event.get("event_type") == "artifact_bindings_corrected"
    )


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
    if _is_pipeline_settlement_event(event):
        raise _error("PIPELINE_SETTLEMENT_REQUIRES_DEDICATED_WRITER")
    # A non-string ``event_type`` can never match a writer key, so narrowing here
    # changes nothing except making that reasoning visible.
    command = (
        PROVENANCE_EVENT_WRITERS.get(event_type)
        if isinstance(event_type, str)
        else None
    )
    if command is not None and event_type != "verification_recorded":
        raise _error(
            f"PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:{event_type}:{command}"
        )
    if event_type == "integration_recorded" and isinstance(event, dict):
        payload = event.get("payload")
        if isinstance(payload, dict):
            operation = payload.get("operation")
            expected_set = payload.get("expected_head_set")
            result_set = payload.get("result_ref_set")
            # A carry operation whose expected and result ref sets are identical
            # arrives no code: recording it as ``merge``/``cherry_pick``/
            # ``rebase`` would project an ``integration_state`` that is
            # indistinguishable from real code arrival.  Historical events
            # replay untouched — this boundary refuses only new appends.
            if (
                operation in {"merge", "cherry_pick", "rebase"}
                and expected_set == result_set
            ):
                raise _error(f"NO_OP_INTEGRATION_ARRIVES_NO_CODE:{operation}")
    return append_event(root, event, expected_heads)


def append_artifact_binding_correction_batch(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
) -> dict[str, Any]:
    """Append one bounded correction relation after proving replacement bytes.

    This writer is the sole authority route for an
    ``artifact_bindings_corrected`` event.  Projection can prove that the
    correction preserves artifact identity and replaces the currently effective
    locator; only this CAS-locked boundary can prove that the replacement
    locator actually resolves to the artifact's immutable raw bytes.
    """

    if not _is_artifact_binding_correction_event(event):
        raise _error("ARTIFACT_BINDING_CORRECTION_REQUIRES_CORRECTION_EVENT")

    from .artifact_binding import verify_artifact_binding_corrections_at_revision

    def authority_check(graph: Graph, sealed: dict[str, Any]) -> None:
        verify_artifact_binding_corrections_at_revision(
            root, graph, sealed.get("payload")
        )

    return _append_event(root, event, expected_heads, authority_check=authority_check)


def _require_verification_batch_event(
    event: Any, expected_type: str, label: str
) -> dict[str, Any]:
    if not isinstance(event, dict) or event.get("event_type") != expected_type:
        raise _error(f"VERIFICATION_BATCH_REQUIRES_{label}")
    return copy.deepcopy(event)


def _seal_verification_batch(
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    observation_events: list[dict[str, Any]],
    verification_event: dict[str, Any],
    parents: tuple[str, ...],
    existing_events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Seal only the fixed verification chain; no generic event-list exists."""

    run = _require_verification_batch_event(run_event, "run_recorded", "RUN")
    artifact = _require_verification_batch_event(
        artifact_event, "artifact_registered", "ARTIFACT"
    )
    if not isinstance(observation_events, list) or not observation_events:
        raise _error("VERIFICATION_BATCH_OBSERVATIONS_REQUIRED")
    observations = [
        _require_verification_batch_event(event, "observation_recorded", "OBSERVATION")
        for event in observation_events
    ]
    verification = _require_verification_batch_event(
        verification_event, "verification_recorded", "CLOSURE"
    )
    payload = verification.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    supplied_emitter = payload.get("emitted_by")
    if supplied_emitter is not None and supplied_emitter != "impl-verify":
        raise _error("VERIFICATION_WRITER_MISMATCH")
    payload["emitted_by"] = "impl-verify"

    sealed = [seal_event(run, parents)]
    sealed.append(seal_event(artifact, (sealed[-1]["event_id"],)))
    for observation in observations:
        sealed.append(seal_event(observation, (sealed[-1]["event_id"],)))
    sealed.append(seal_event(verification, (sealed[-1]["event_id"],)))
    candidate_events = list(existing_events)
    for event in sealed:
        _require_recorded_at_not_before_parents(event, candidate_events)
        _require_recorded_at_not_ahead_of_writer_clock(event, candidate_events)
        candidate_events.append(event)
    return sealed


def _verification_batch_journal(
    base_events: list[dict[str, Any]], batch: list[dict[str, Any]]
) -> dict[str, Any]:
    """Build the durable descriptor needed to resume exactly this batch."""

    journal = {
        "schema": VERIFICATION_BATCH_SCHEMA,
        "base_events": [
            {"event_id": event["event_id"], "event_digest": event["event_digest"]}
            for event in sorted(base_events, key=lambda item: item["event_id"])
        ],
        "events": batch,
    }
    journal["digest"] = sha256(journal)
    return journal


def _validate_verification_batch_shape(events: list[dict[str, Any]]) -> None:
    if len(events) < 4:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    expected_types = ["run_recorded", "artifact_registered"]
    if [event["event_type"] for event in events[:2]] != expected_types:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    if any(event["event_type"] != "observation_recorded" for event in events[2:-1]):
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    if events[-1]["event_type"] != "verification_recorded":
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    for parent, child in zip(events, events[1:], strict=False):
        if child["parents"] != [parent["event_id"]]:
            raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")


def _read_verification_batch_transaction(
    root: Path | str,
) -> dict[str, Any] | None:
    path = verification_batch_transaction_path(root)
    if not path.exists():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_UNREADABLE") from exc
    if not isinstance(raw, dict) or set(raw) != {
        "schema",
        "base_events",
        "events",
        "digest",
    }:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    if raw.get("schema") != VERIFICATION_BATCH_SCHEMA:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    raw_base_events = raw.get("base_events")
    raw_events = raw.get("events")
    if not isinstance(raw_base_events, list) or not isinstance(raw_events, list):
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    base_events: list[dict[str, str]] = []
    for item in raw_base_events:
        if not isinstance(item, dict) or set(item) != {"event_id", "event_digest"}:
            raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
        try:
            base_events.append(
                {
                    "event_id": require_id(item["event_id"], "verification_batch.base"),
                    "event_digest": validate_digest(
                        item["event_digest"], "verification_batch.base"
                    ),
                }
            )
        except GraphError as exc:
            raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID") from exc
    if [item["event_id"] for item in base_events] != sorted(
        item["event_id"] for item in base_events
    ) or len({item["event_id"] for item in base_events}) != len(base_events):
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    if raw.get("digest") != sha256(
        {
            "schema": raw["schema"],
            "base_events": raw_base_events,
            "events": raw_events,
        }
    ):
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_DIGEST_MISMATCH")
    try:
        events = [validate_envelope(event) for event in raw_events]
    except GraphError as exc:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID") from exc
    if len({event["event_id"] for event in events}) != len(events):
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_INVALID")
    _validate_verification_batch_shape(events)
    return {"base_events": base_events, "events": events}


def _delete_verification_batch_transaction(root: Path | str) -> None:
    path = verification_batch_transaction_path(root)
    try:
        # The journal is the only recovery route until every event directory
        # entry is durable.  Sync it before deleting the journal, then sync the
        # journal's own parent after deletion.
        _fsync_directory(events_path(root))
        path.unlink()
        _fsync_directory(path.parent)
    except OSError as exc:
        raise LedgerError("VERIFICATION_BATCH_JOURNAL_UNWRITABLE") from exc


def _commit_verified_batch_locked(
    root: Path | str, batch: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Durably write the batch already validated before its journal was made.

    This is deliberately smaller than recovery: the normal writer still holds
    the authoritative projection, has re-hashed the artifact, and has checked
    the full candidate before making the journal durable. Replaying that same
    graph again here would make the ordinary path pay recovery's crash-only
    cost. If an event write is interrupted, the journal remains and the public
    recovery path performs the complete independent replay before resuming.
    """

    directory = events_path(root)
    for event in batch:
        _write_event_file(directory, event)
    _delete_verification_batch_transaction(root)
    return batch


def _recover_verification_batch_locked(
    root: Path | str, artifact_file: Path | str | None
) -> list[dict[str, Any]] | None:
    """Finish the one durable verification chain while both writer locks hold."""

    journal = _read_verification_batch_transaction(root)
    if journal is None:
        return None
    if artifact_file is None:
        raise LedgerError("VERIFICATION_BATCH_ARTIFACT_FILE_REQUIRED")
    directory = events_path(root)
    try:
        existing_events = _load_event_files(directory)
    except LedgerError as exc:
        raise LedgerError("VERIFICATION_BATCH_RECOVERY_CONFLICT") from exc
    by_id = {event["event_id"]: event for event in existing_events}
    base_events = journal["base_events"]
    batch = journal["events"]
    base_ids = {item["event_id"] for item in base_events}
    batch_ids = [event["event_id"] for event in batch]
    for item in base_events:
        existing = by_id.get(item["event_id"])
        if existing is None or existing["event_digest"] != item["event_digest"]:
            raise LedgerError("VERIFICATION_BATCH_RECOVERY_CONFLICT")
    if set(by_id) - base_ids - set(batch_ids):
        raise LedgerError("VERIFICATION_BATCH_RECOVERY_CONFLICT")
    present = [event_id for event_id in batch_ids if event_id in by_id]
    if present != batch_ids[: len(present)]:
        raise LedgerError("VERIFICATION_BATCH_RECOVERY_CONFLICT")
    for event in batch:
        existing = by_id.get(event["event_id"])
        if existing is not None and not _same_event(existing, event):
            raise LedgerError("VERIFICATION_BATCH_RECOVERY_CONFLICT")
    # Validate the exact intended full chain before writing any missing tail.
    base_projection_events = [by_id[item["event_id"]] for item in base_events]
    base_graph = build_graph(base_projection_events)
    _validate_verification_batch_artifact(base_graph, batch[1], artifact_file)
    build_graph([*base_projection_events, *batch])
    for event in batch:
        if event["event_id"] not in by_id:
            _write_event_file(directory, event)
            by_id[event["event_id"]] = event
    _delete_verification_batch_transaction(root)
    return batch


def recover_verification_batch(
    root: Path | str, *, artifact_file: Path | str | None = None
) -> list[dict[str, Any]] | None:
    """Recover only the fixed pending verification batch, if one exists."""

    if _sidecar_is_active(root):
        # A sidecar transaction cannot be half-visible. A durable legacy
        # verification journal therefore remains a fatal recovery state after
        # a later cutover; silently returning ``None`` would hide the only
        # description of its potentially partial batch.
        if verification_batch_transaction_path(root).exists():
            raise LedgerError("VERIFICATION_BATCH_RECOVERY_REQUIRED")
        # A sidecar transaction becomes visible at one immutable ref update, so
        # no worktree journal can be pending or recovered.
        return None
    _raise_if_initialization_pending(root)
    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory.parent / LOCK_FILE
    lock_path.touch(exist_ok=True)
    with lock_path.open("a+") as lock:
        _acquire_local_lock(lock)
        try:
            return _recover_verification_batch_locked(root, artifact_file)
        finally:
            _release_local_lock(lock)


def _validate_verification_batch_artifact(
    graph: Graph,
    artifact_event: dict[str, Any],
    artifact_file: Path | str,
    *,
    require_document_ref_set: bool = False,
) -> None:
    """Re-read the verification report and bind its locator under the CAS lock."""

    from .digests import DigestError, file_digest
    from .locator import bind_document_ref

    payload = artifact_event["payload"]
    if require_document_ref_set and "document_ref_set" not in payload:
        raise _error("ARTIFACT_DOCUMENT_REF_SET_REQUIRED")
    declared_digest = validate_digest(
        payload.get("content_digest"), "artifact.content_digest"
    )
    try:
        actual_digest = file_digest(artifact_file)
    except DigestError as exc:
        raise LedgerError(str(exc)) from exc
    if declared_digest != actual_digest:
        raise _error("ARTIFACT_DIGEST_BYTES_MISMATCH")
    bind_document_ref(
        payload.get("document_ref"),
        "document_ref",
        ref_set=validate_ref_set(
            payload.get("document_ref_set", payload.get("ref_set")),
            "artifact.document_ref_set",
        ),
        repo_keys_by_repo_id={
            repo_id: repository["repo_key"]
            for repo_id, repository in graph.repositories.items()
        },
    )


def append_verification_batch(
    root: Path | str,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    observation_events: list[dict[str, Any]],
    verification_event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
) -> list[dict[str, Any]]:
    """Commit one recoverable ``run → artifact → observations → closure`` batch.

    This is intentionally the only multi-event writer.  Its parameters name
    every legal position in the sequence rather than accepting an arbitrary
    event list, and a durable journal makes interruption either resumable or
    visibly unreadable until recovery completes.
    """

    if _sidecar_is_active(root):
        return _append_sidecar_verification_batch(
            root,
            run_event=run_event,
            artifact_event=artifact_event,
            observation_events=observation_events,
            verification_event=verification_event,
            expected_heads=expected_heads,
            artifact_file=artifact_file,
        )
    _raise_if_verification_batch_pending(root)
    _raise_if_initialization_pending(root)
    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory.parent / LOCK_FILE
    lock_path.touch(exist_ok=True)
    with lock_path.open("a+") as lock:
        _acquire_local_lock(lock)
        try:
            _raise_if_verification_batch_pending(root)
            _raise_if_initialization_pending(root)
            with replay_ref_signatures():
                existing_events = _load_event_files(directory)
                graph = build_graph(existing_events)
                actual_heads = graph.heads
                normalized_expected = normalize_heads(expected_heads)
                if not normalized_expected or normalized_expected != actual_heads:
                    raise StaleGraphHead(
                        "STALE_GRAPH_HEAD:expected="
                        + ",".join(normalized_expected)
                        + ";actual="
                        + ",".join(actual_heads)
                    )
                batch = _seal_verification_batch(
                    run_event=run_event,
                    artifact_event=artifact_event,
                    observation_events=observation_events,
                    verification_event=verification_event,
                    parents=actual_heads,
                    existing_events=existing_events,
                )
                _validate_verification_batch_artifact(graph, batch[1], artifact_file)
                if len(graph.heads) != 1:
                    # The fast in-memory application below is a
                    # one-head optimization. A parallel frontier
                    # must still receive the ordinary writer's
                    # full-candidate validation, which correctly
                    # yields its existing reconciliation refusal.
                    build_graph([*existing_events, *batch])
                else:
                    for event in batch:
                        _apply_candidate_to_authoritative_projection(
                            graph, existing_events, event
                        )
                journal = _verification_batch_journal(existing_events, batch)
                write_atomic_json(
                    verification_batch_transaction_path(root),
                    journal,
                    error="VERIFICATION_BATCH_JOURNAL_UNWRITABLE",
                )
                return _commit_verified_batch_locked(root, batch)
        finally:
            _release_local_lock(lock)


def finalize_pipeline_verification_batch(
    root: Path | str,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    observation_events: list[dict[str, Any]],
    verification_event: dict[str, Any],
    settlement_event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
    invocation_id: str,
) -> dict[str, Any]:
    """Publish one verification closure and its report settlement atomically.

    Verification has a fixed multi-event chain, so it cannot be routed through
    the generic document finaliser.  The report's source commit is proven at
    the original graph frontier; the closure then records what was verified at
    that semantic code revision before the final settlement advances the graph
    to the report-containing revision.  No intermediate receipt is visible.
    """

    if not _sidecar_is_active(root):
        raise LedgerError("PIPELINE_SETTLEMENT_REQUIRES_SIDECAR")
    normalized_expected = normalize_heads(expected_heads)
    from .settlement import SettlementError, settle_pipeline_invocation as settle

    with _sidecar_lock(root), replay_ref_signatures():
        existing_events = _load_authoritative_events(root)
        graph = build_graph(existing_events)
        actual_heads = graph.heads
        recovered = _recover_pipeline_verification_finalization(
            graph,
            run_event=run_event,
            artifact_event=artifact_event,
            observation_events=observation_events,
            verification_event=verification_event,
            settlement_event=settlement_event,
            expected_heads=normalized_expected,
            invocation_id=invocation_id,
        )
        if recovered is not None:
            return {"events": recovered, "receipt": None, "recovered": True}
        if not normalized_expected or normalized_expected != actual_heads:
            raise StaleGraphHead(
                "STALE_GRAPH_HEAD:expected="
                + ",".join(normalized_expected)
                + ";actual="
                + ",".join(actual_heads)
            )
        try:
            prepared = settle(
                root,
                settlement_event,
                list(normalized_expected),
                invocation_id=invocation_id,
            )
        except SettlementError as exc:
            raise LedgerError(str(exc)) from exc
        batch = _seal_verification_batch(
            run_event=run_event,
            artifact_event=artifact_event,
            observation_events=observation_events,
            verification_event=verification_event,
            parents=actual_heads,
            existing_events=existing_events,
        )
        _validate_pipeline_artifact_settlement_binding(
            graph, batch[1], prepared.event, artifact_file
        )
        build_graph([*existing_events, *batch])
        settlement = seal_event(prepared.event, batch[-1]["event_id"])
        candidates = [*existing_events, *batch]
        _require_recorded_at_not_before_parents(settlement, candidates)
        _require_recorded_at_not_ahead_of_writer_clock(settlement, candidates)
        build_graph([*candidates, settlement])
        try:
            publish_sidecar_events(root, [*batch, settlement])
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
        return {
            "events": [*batch, settlement],
            "receipt": prepared.receipt,
            "recovered": False,
        }


def _append_sidecar_verification_batch(
    root: Path | str,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    observation_events: list[dict[str, Any]],
    verification_event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
) -> list[dict[str, Any]]:
    """Publish the fixed verification chain as one immutable sidecar ref."""

    with _sidecar_lock(root), replay_ref_signatures():
        existing_events = _load_authoritative_events(root)
        graph = build_graph(existing_events)
        actual_heads = graph.heads
        normalized_expected = normalize_heads(expected_heads)
        if not normalized_expected or normalized_expected != actual_heads:
            raise StaleGraphHead(
                "STALE_GRAPH_HEAD:expected="
                + ",".join(normalized_expected)
                + ";actual="
                + ",".join(actual_heads)
            )
        batch = _seal_verification_batch(
            run_event=run_event,
            artifact_event=artifact_event,
            observation_events=observation_events,
            verification_event=verification_event,
            parents=actual_heads,
            existing_events=existing_events,
        )
        _validate_verification_batch_artifact(
            graph,
            batch[1],
            artifact_file,
            require_document_ref_set=True,
        )
        build_graph([*existing_events, *batch])
        try:
            publish_sidecar_events(root, batch)
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
        return batch


def register_finalized_artifact(
    root: Path | str,
    event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
) -> dict[str, Any]:
    """Register an artifact only when its declared digest matches final bytes
    and its locator names a revision the graph actually admitted.

    The local filename is deliberately an invocation input, never persisted in
    the graph.  The event retains only a portable document locator and the raw
    byte digest, so a later host can verify a copied artifact independently.

    Both halves of that record are checked here, because this is the write that
    makes them authoritative.  Digest binding without locator binding accepted an
    artifact recorded at a revision nobody admitted, and every guide, report and
    receipt enters through this function.  The counterpart check inside
    ``_apply_artifact`` stays a bare syntax check on purpose: it runs on the
    projection path, so binding there would retro-validate every historical
    locator on each :func:`load_graph`, and an immutable event cannot be
    repaired.
    """

    # Imported here rather than at module scope: `locator` imports this module
    # for the locator grammar, so a top-level import would be a cycle.
    from .digests import DigestError, file_digest
    from .locator import bind_document_ref

    if not isinstance(event, dict) or event.get("event_type") != "artifact_registered":
        raise _error("FINALIZED_ARTIFACT_REQUIRES_ARTIFACT_EVENT")
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    declared_digest = payload.get("content_digest")
    sidecar_active = _sidecar_is_active(root)
    if sidecar_active and "document_ref_set" not in payload:
        raise _error("ARTIFACT_DOCUMENT_REF_SET_REQUIRED")
    if sidecar_active:
        semantic_ref_set = validate_ref_set(payload.get("ref_set"), "artifact.ref_set")
        document_ref_set = validate_ref_set(
            payload.get("document_ref_set"), "artifact.document_ref_set"
        )
        if not ref_sets_equal(semantic_ref_set, document_ref_set):
            raise _error("PIPELINE_FINALIZATION_REQUIRES_DEDICATED_WRITER")

    def authority_check(graph: Graph, _sealed: dict[str, Any]) -> None:
        try:
            actual_digest = file_digest(artifact_file)
        except DigestError as exc:
            raise LedgerError(str(exc)) from exc
        if declared_digest != actual_digest:
            raise _error("ARTIFACT_DIGEST_BYTES_MISMATCH")
        bind_document_ref(
            payload.get("document_ref"),
            "document_ref",
            ref_set=validate_ref_set(
                payload.get("document_ref_set", payload.get("ref_set")),
                "artifact.document_ref_set",
            ),
            repo_keys_by_repo_id={
                repo_id: repository["repo_key"]
                for repo_id, repository in graph.repositories.items()
            },
        )
        if sidecar_active and not ref_set_matches_current(
            document_ref_set, graph.current_refs
        ):
            raise StaleGraphHead("STALE_CODE_HEAD:artifact.document_ref_set")

    return _append_event(root, event, expected_heads, authority_check=authority_check)


def prepare_pipeline_settlement(
    root: Path | str,
    *,
    invocation_id: str,
    expected_ref_set: list[dict[str, Any]],
    allowed_paths: list[str],
    document_bindings: list[dict[str, str]],
) -> dict[str, Any]:
    """Persist the non-worktree proof before a pipeline finalisation commit.

    This is deliberately a separate, explicit phase: it records the base and
    the only source paths an invocation is permitted to commit before it knows
    the result SHA.  The graph itself is unchanged until
    :func:`finalize_pipeline_artifact` verifies that result and publishes the
    dedicated atomic sidecar transaction.
    """

    if not _sidecar_is_active(root):
        raise LedgerError("PIPELINE_SETTLEMENT_REQUIRES_SIDECAR")
    from .settlement import SettlementError, prepare_pipeline_settlement as prepare

    try:
        return prepare(
            root,
            invocation_id=invocation_id,
            expected_ref_set=expected_ref_set,
            allowed_paths=allowed_paths,
            document_bindings=document_bindings,
        )
    except SettlementError as exc:
        raise LedgerError(str(exc)) from exc


def _validate_pipeline_artifact_settlement_binding(
    graph: Graph,
    artifact_event: dict[str, Any],
    prepared_settlement_event: dict[str, Any],
    artifact_file: Path | str,
) -> None:
    """Bind the registered artifact to the one source blob settlement proved.

    The host proof must not merely show that *some* document changed in the
    final commit.  The artifact being registered needs to name the same path,
    digest, and document ref set, otherwise a caller could settle ``a.md`` and
    smuggle a local ``b.md`` into the graph under that movement.
    """

    from .locator import parse_document_ref

    payload = artifact_event.get("payload")
    if not isinstance(payload, dict):
        raise _error("INVALID_PAYLOAD")
    if "document_ref_set" not in payload:
        raise _error("ARTIFACT_DOCUMENT_REF_SET_REQUIRED")
    document_ref_set = validate_ref_set(
        payload.get("document_ref_set"), "artifact.document_ref_set"
    )
    settlement_payload = prepared_settlement_event.get("payload")
    if not isinstance(settlement_payload, dict):
        raise _error("PIPELINE_SETTLEMENT_PROOF_REQUIRED")
    result_ref_set = validate_ref_set(
        settlement_payload.get("result_ref_set"), "integration.result_ref_set"
    )
    if not ref_sets_equal(document_ref_set, result_ref_set):
        raise _error("PIPELINE_FINALIZATION_DOCUMENT_REF_SET_MISMATCH")
    proof = settlement_payload.get("pipeline_settlement")
    if not isinstance(proof, dict):
        raise _error("PIPELINE_SETTLEMENT_PROOF_REQUIRED")
    bindings = proof.get("document_bindings")
    if not isinstance(bindings, list):
        raise _error("PIPELINE_SETTLEMENT_DOCUMENT_BINDINGS_REQUIRED")
    locator = parse_document_ref(payload.get("document_ref"), "document_ref")
    declared_digest = validate_digest(
        payload.get("content_digest"), "artifact.content_digest"
    )
    matching = [
        binding
        for binding in bindings
        if isinstance(binding, dict) and binding.get("path") == locator.path
    ]
    if len(matching) != 1:
        raise _error("PIPELINE_FINALIZATION_DOCUMENT_BINDING_MISMATCH")
    if matching[0].get("digest") != declared_digest:
        raise _error("PIPELINE_FINALIZATION_DOCUMENT_DIGEST_MISMATCH")
    _validate_verification_batch_artifact(
        graph,
        artifact_event,
        artifact_file,
        require_document_ref_set=True,
    )


def _same_pipeline_finalization_draft(
    stored: dict[str, Any], draft: dict[str, Any], *, settlement: bool = False
) -> bool:
    """Compare a retry draft with a sealed finalisation event safely.

    A retry seals at a different wall-clock second, so identity alone cannot
    prove it is resuming the same invocation.  The static producer fields must
    agree; the settlement event additionally acquires its host-proof and result
    ref set only after the source commit exists.
    """

    for key in ("event_id", "event_type", "project", "scope"):
        if stored.get(key) != draft.get(key):
            return False
    stored_payload = stored.get("payload")
    draft_payload = draft.get("payload")
    if not isinstance(stored_payload, dict) or not isinstance(draft_payload, dict):
        return False
    if not settlement:
        return stored_payload == draft_payload
    for key in (
        "operation",
        "expected_head_set",
        "attempt_ids",
        "attempt_source_ref_sets",
        "case_ids",
    ):
        if stored_payload.get(key) != draft_payload.get(key):
            return False
    return stored_payload.get("operation") == "pipeline_settlement"


def _recover_pipeline_artifact_finalization(
    graph: Graph,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    settlement_event: dict[str, Any],
    expected_heads: tuple[str, ...],
    invocation_id: str,
) -> list[dict[str, Any]] | None:
    """Recognize a fully published sidecar batch after a caller crash.

    Sidecar publication has one visibility point.  Therefore the three event
    IDs are either all absent or all present; a partial chain is corruption or
    an attempt to reconstruct the protected writer with generic appends.
    """

    drafts = [run_event, artifact_event, settlement_event]
    if not all(isinstance(draft, dict) for draft in drafts):
        return None
    raw_ids = [draft.get("event_id") for draft in drafts]
    if not all(isinstance(event_id, str) for event_id in raw_ids):
        return None
    ids = [str(event_id) for event_id in raw_ids]
    stored = [graph.events.get(event_id) for event_id in ids]
    if not any(stored):
        return None
    if any(event is None for event in stored):
        raise LedgerError("PIPELINE_FINALIZATION_RECOVERY_CONFLICT")
    run, artifact, settlement = stored
    assert run is not None and artifact is not None and settlement is not None
    if (
        run.get("parents") != list(expected_heads)
        or artifact.get("parents") != [run["event_id"]]
        or settlement.get("parents") != [artifact["event_id"]]
        or not _same_pipeline_finalization_draft(run, run_event)
        or not _same_pipeline_finalization_draft(artifact, artifact_event)
        or not _same_pipeline_finalization_draft(
            settlement, settlement_event, settlement=True
        )
    ):
        raise LedgerError("PIPELINE_FINALIZATION_RECOVERY_CONFLICT")
    proof = settlement.get("payload", {}).get("pipeline_settlement")
    if not isinstance(proof, dict) or proof.get("invocation_id") != invocation_id:
        raise LedgerError("PIPELINE_FINALIZATION_RECOVERY_CONFLICT")
    return [run, artifact, settlement]


def _same_pipeline_verification_draft(
    stored: dict[str, Any], draft: dict[str, Any]
) -> bool:
    """Compare a verification draft after its canonical emitter default.

    ``_seal_verification_batch`` owns the compatibility default for old callers
    that omit ``emitted_by``.  A retry must compare the same canonical payload
    rather than treating that harmless omission as a different invocation, but
    it must never accept any other emitter or payload change.
    """

    normalized = copy.deepcopy(draft)
    payload = normalized.get("payload")
    if not isinstance(payload, dict):
        return False
    if normalized.get("event_type") == "verification_recorded":
        supplied_emitter = payload.get("emitted_by")
        if supplied_emitter is None:
            payload["emitted_by"] = "impl-verify"
        elif supplied_emitter != "impl-verify":
            return False
    return _same_pipeline_finalization_draft(stored, normalized)


def _recover_pipeline_verification_finalization(
    graph: Graph,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    observation_events: list[dict[str, Any]],
    verification_event: dict[str, Any],
    settlement_event: dict[str, Any],
    expected_heads: tuple[str, ...],
    invocation_id: str,
) -> list[dict[str, Any]] | None:
    """Recognize exactly one fully published verification finalisation.

    Sidecar publication is atomic, but a caller can still crash after that
    publish and before it receives the result.  Retrying may therefore find a
    different current graph head.  It is safe to return the old result only if
    every member of the fixed chain is already present, each draft still means
    the same thing, and the stored parent chain starts at the exact supplied
    frontier.  A partial or altered chain is never a retry: fail closed rather
    than allowing a generic prior event to masquerade as a verified closure.
    """

    if not isinstance(observation_events, list) or not observation_events:
        return None
    drafts: list[Any] = [
        run_event,
        artifact_event,
        *observation_events,
        verification_event,
        settlement_event,
    ]
    if not all(isinstance(draft, dict) for draft in drafts):
        return None
    ids = [draft.get("event_id") for draft in drafts]
    if not all(isinstance(event_id, str) for event_id in ids) or len(set(ids)) != len(
        ids
    ):
        return None
    stored = [graph.events.get(event_id) for event_id in ids]
    if not any(stored):
        return None
    if any(event is None for event in stored):
        raise LedgerError("PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT")
    chain = [event for event in stored if event is not None]
    expected_types = [
        "run_recorded",
        "artifact_registered",
        *("observation_recorded" for _ in observation_events),
        "verification_recorded",
        "integration_recorded",
    ]
    if [event.get("event_type") for event in chain] != expected_types:
        raise LedgerError("PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT")
    parent_ids = list(expected_heads)
    for event in chain:
        if event.get("parents") != parent_ids:
            raise LedgerError("PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT")
        parent_ids = [event["event_id"]]
    if (
        not _same_pipeline_finalization_draft(chain[0], run_event)
        or not _same_pipeline_finalization_draft(chain[1], artifact_event)
        or any(
            not _same_pipeline_finalization_draft(stored_event, draft)
            for stored_event, draft in zip(chain[2:-2], observation_events, strict=True)
        )
        or not _same_pipeline_verification_draft(chain[-2], verification_event)
        or not _same_pipeline_finalization_draft(
            chain[-1], settlement_event, settlement=True
        )
    ):
        raise LedgerError("PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT")
    proof = chain[-1].get("payload", {}).get("pipeline_settlement")
    if not isinstance(proof, dict) or proof.get("invocation_id") != invocation_id:
        raise LedgerError("PIPELINE_VERIFICATION_FINALIZATION_RECOVERY_CONFLICT")
    return chain


def finalize_pipeline_artifact(
    root: Path | str,
    *,
    run_event: dict[str, Any],
    artifact_event: dict[str, Any],
    settlement_event: dict[str, Any],
    expected_heads: Iterable[str] | str | None,
    artifact_file: Path | str,
    invocation_id: str,
) -> dict[str, Any]:
    """Atomically publish a document run, its artifact, and owned settlement.

    The source document has already been committed when this writer starts.
    It validates the committed document through the settlement proof, validates
    its local final bytes and locator, then publishes the complete graph chain
    in one immutable sidecar transaction.  There is intentionally no generic
    multi-event append API: this is the only legal shape that couples a
    document finalisation to an automatic code-head settlement.
    """

    if not _sidecar_is_active(root):
        raise LedgerError("PIPELINE_SETTLEMENT_REQUIRES_SIDECAR")
    if run_event.get("event_type") != "run_recorded":
        raise GraphError("PIPELINE_FINALIZATION_REQUIRES_RUN_EVENT")
    if artifact_event.get("event_type") != "artifact_registered":
        raise GraphError("PIPELINE_FINALIZATION_REQUIRES_ARTIFACT_EVENT")
    normalized_expected = normalize_heads(expected_heads)
    from .settlement import SettlementError, settle_pipeline_invocation as settle

    with _sidecar_lock(root), replay_ref_signatures():
        existing_events = _load_authoritative_events(root)
        graph = build_graph(existing_events)
        actual_heads = graph.heads
        recovered = _recover_pipeline_artifact_finalization(
            graph,
            run_event=run_event,
            artifact_event=artifact_event,
            settlement_event=settlement_event,
            expected_heads=normalized_expected,
            invocation_id=invocation_id,
        )
        if recovered is not None:
            return {"events": recovered, "receipt": None, "recovered": True}
        if not normalized_expected or normalized_expected != actual_heads:
            raise StaleGraphHead(
                "STALE_GRAPH_HEAD:expected="
                + ",".join(normalized_expected)
                + ";actual="
                + ",".join(actual_heads)
            )
        try:
            prepared = settle(
                root,
                settlement_event,
                list(normalized_expected),
                invocation_id=invocation_id,
            )
        except SettlementError as exc:
            raise LedgerError(str(exc)) from exc
        drafts = [run_event, artifact_event, prepared.event]
        sealed_events: list[dict[str, Any]] = []
        for index, draft in enumerate(drafts):
            parents = graph.heads
            sealed = seal_event(draft, parents)
            candidates = [*existing_events, *sealed_events]
            _require_recorded_at_not_before_parents(sealed, candidates)
            _require_recorded_at_not_ahead_of_writer_clock(sealed, candidates)
            if index == 1:
                _validate_pipeline_artifact_settlement_binding(
                    graph, sealed, prepared.event, artifact_file
                )
            _apply_candidate_to_authoritative_projection(graph, candidates, sealed)
            sealed_events.append(sealed)
        try:
            publish_sidecar_events(root, sealed_events)
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
        return {
            "events": sealed_events,
            "receipt": prepared.receipt,
            "recovered": False,
        }


def verify_finalized_artifact(
    root: Path | str, artifact_id: str, artifact_file: Path | str
) -> dict[str, Any]:
    """Detect a post-registration mutation without trusting a mutable path."""

    from .digests import DigestError, file_digest

    graph = load_graph(root)
    artifact = graph._artifact(artifact_id)
    try:
        actual_digest = file_digest(artifact_file)
    except DigestError as exc:
        return {"status": "unavailable", "reasons": [str(exc)]}
    if actual_digest != artifact["content_digest"]:
        return {
            "status": "invalid",
            "reasons": ["ARTIFACT_BYTES_MUTATED"],
            "artifact_id": artifact_id,
            "expected_digest": artifact["content_digest"],
            "actual_digest": actual_digest,
        }
    return {
        "status": "complete",
        "artifact_id": artifact_id,
        "content_digest": actual_digest,
    }


def _expected_initialization_events(
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build the genesis pair a ledger opens with.

    Neither clock check runs here, and neither can fire: both events are
    constructed below with no ``recorded_at`` key at all, so :func:`seal_event`
    stamps each with :func:`utc_now` and the result is correct by construction.
    There is no caller-supplied stamp on this path — the receipt that *may*
    carry one is checked in :func:`_initialize_ledger`, where it is sealed.
    """

    project: dict[str, str] = {"project_id": project_id, "project_key": project_key}
    if initiative_id is not None:
        project["initiative_id"] = initiative_id
    refs = validate_ref_set(initial_ref_set, "initial_ref_set")
    if any(ref["repo_id"] != repo_id for ref in refs):
        raise _error("REPO_SCOPE_MISMATCH")
    project_event = seal_event(
        {
            "event_id": "evt_project_"
            + hashlib.sha256(project_id.encode()).hexdigest()[:16],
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
            "scope": [
                {"repo_id": repo_id, "component": ref["component"]} for ref in refs
            ],
            "payload": {
                "repo_id": repo_id,
                "repo_key": repo_key,
                "initial_ref_set": refs,
            },
        },
        project_event["event_id"],
    )
    # Validate the whole batch before the first durable event file exists.
    build_graph([project_event, repository_event])
    return project_event, repository_event


def _same_event(left: dict[str, Any], right: dict[str, Any]) -> bool:
    return canonical_json(left) == canonical_json(right)


def _initialization_inputs_match(
    events: list[dict[str, Any]],
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None,
    receipt_event_id: str | None = None,
) -> bool:
    expected_project: dict[str, str] = {
        "project_id": project_id,
        "project_key": project_key,
    }
    if initiative_id is not None:
        expected_project["initiative_id"] = initiative_id
    try:
        expected_refs = validate_ref_set(initial_ref_set, "initial_ref_set")
    except GraphError:
        return False
    # A recovered journal must hold the same batch *shape* this call asked for.
    # Completing a two-event journal for a caller who also has a receipt would
    # report success while the receipt was never written.
    if len(events) != (2 if receipt_event_id is None else 3):
        return False
    if receipt_event_id is not None and events[2]["event_id"] != receipt_event_id:
        return False
    project_event, repository_event = events[0], events[1]
    return (
        project_event["project"] == expected_project
        and repository_event["project"] == expected_project
        and repository_event["payload"].get("repo_id") == repo_id
        and repository_event["payload"].get("repo_key") == repo_key
        and ref_sets_equal(
            repository_event["payload"].get("initial_ref_set", []), expected_refs
        )
    )


def _recover_initialization_locked(root: Path | str) -> list[dict[str, Any]] | None:
    expected_events = _read_initialization_transaction(root)
    if expected_events is None:
        return None
    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    existing_events = (
        _load_event_files(directory) if _ledger_has_event_files(root) else []
    )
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
    return expected_events


def _abort_initialization(root: Path | str, events: list[dict[str, Any]]) -> None:
    """Remove exactly the events this initialization committed.

    Called only from inside the initialization transaction, while both of its
    locks are still held and after a caller-supplied postflight has refused the
    resulting ledger.  No other writer can have observed these files and no
    record can point at them, so this aborts a transaction rather than rewriting
    an append-only history — the alternative, returning a failure while a
    half-usable genesis stays on disk, is the state this transaction exists to
    prevent.
    """

    directory = events_path(root)
    for event in events:
        (directory / event_filename(event["event_digest"])).unlink(missing_ok=True)
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def recover_initialization(root: Path | str) -> list[dict[str, Any]] | None:
    """Finish exactly the initialization batch recorded in its recovery journal.

    The journal holds two events, or three when a root review's receipt was
    committed with its genesis; the replay is the same either way.
    """

    if _sidecar_is_active(root):
        return None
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


def _initialize_ledger(
    root: Path | str,
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    initiative_id: str | None,
    receipt_event: dict[str, Any] | None,
    postflight: Callable[[], None] | None,
) -> list[dict[str, Any]]:
    """Deliberately left whole: commit one initialization batch or leave the ledger untouched.

    Everything from the compare-and-swap against ``GENESIS`` to the last event
    file happens under both locks, so a competitor either wins the race outright
    — this call then writes nothing and raises :class:`StaleGraphHead` — or
    loses it outright.  There is no intermediate state in which the bootstrap
    exists without whatever the caller batched with it.

    ``postflight`` runs while those locks are still held, which is what lets a
    refusal be answered by removing the batch: at that instant no other writer
    has seen the files.  It is a callable rather than a direct ``lint`` call
    because :mod:`lineage.linter` imports this module, so calling it from here
    would be an import cycle.

    Splitting this orchestration would separate checks from the single atomic
    publication decision they protect, making bootstrap recovery harder to
    audit without reducing the amount of state each helper must understand.
    """

    expected_project, expected_repository = _expected_initialization_events(
        project_id=project_id,
        project_key=project_key,
        repo_id=repo_id,
        repo_key=repo_key,
        initial_ref_set=initial_ref_set,
        initiative_id=initiative_id,
    )
    batch = [expected_project, expected_repository]
    if receipt_event is not None:
        # Validating the whole prospective batch here — before the lock and long
        # before the first event file — is what stops a malformed receipt from
        # coexisting with a written genesis. It replaces the equivalent dry run
        # `ingest_review` used to perform beside its own `init_ledger` call.
        sealed_receipt = seal_event(receipt_event, expected_repository["event_id"])
        _require_recorded_at_not_before_parents(sealed_receipt, [expected_repository])
        _require_recorded_at_not_ahead_of_writer_clock(
            sealed_receipt, [expected_repository]
        )
        batch.append(sealed_receipt)
        build_graph(batch)

    # A Git repository born after the sidecar cutover has no legacy history to
    # migrate.  Publish its complete genesis (and optional review receipt) as
    # one immutable transaction instead of first creating tracked event files.
    # Filesystem-only fixtures remain on the legacy recovery path below; they
    # have no Git common directory in which a sidecar could exist.
    try:
        storage_mode = sidecar_status(root).mode
    except SidecarError as exc:
        if (Path(root) / ".git").exists():
            raise LedgerError(str(exc)) from exc
        storage_mode = None
    if storage_mode in {"cutover-pending", "cutover-broken"}:
        raise LedgerError(
            "SIDECAR_CUTOVER_MARKER_REQUIRED"
            if storage_mode == "cutover-pending"
            else "SIDECAR_CUTOVER_MISSING"
        )
    # A fresh Git checkout may have no legacy events yet and still carry the
    # only durable description of an interrupted legacy bootstrap or
    # verification batch.  Sidecar genesis must not make that recovery route
    # disappear merely because ``sidecar_status`` otherwise reports ``empty``.
    # A bootstrap journal has a deterministic replay path below, so route to
    # it; a verification journal requires its report bytes and cannot be
    # resumed implicitly by a new initialization.
    if verification_batch_transaction_path(root).exists():
        raise LedgerError("VERIFICATION_BATCH_RECOVERY_REQUIRED")
    if storage_mode == "empty" and initialization_transaction_path(root).exists():
        storage_mode = None
    if storage_mode in {"empty", "sidecar"}:
        with _sidecar_lock(root):
            try:
                current_mode = sidecar_status(root).mode
            except SidecarError as exc:
                raise LedgerError(str(exc)) from exc
            if current_mode == "empty":
                try:
                    publish_sidecar_events(root, batch)
                except SidecarError as exc:
                    raise LedgerError(str(exc)) from exc
                if postflight is not None:
                    postflight()
                return batch
            if current_mode != "sidecar":
                raise LedgerError("SIDECAR_INITIALIZATION_STORAGE_CHANGED")
            existing_graph = build_graph(_load_authoritative_events(root))
            existing_events = [
                existing_graph.events[event_id]
                for event_id in existing_graph.topological_order
            ]
            if _initialization_inputs_match(
                existing_events,
                project_id=project_id,
                project_key=project_key,
                repo_id=repo_id,
                repo_key=repo_key,
                initial_ref_set=initial_ref_set,
                initiative_id=initiative_id,
                receipt_event_id=None
                if receipt_event is None
                else batch[2]["event_id"],
            ):
                if postflight is not None:
                    postflight()
                return existing_events
            raise GraphError("LEDGER_ALREADY_INITIALIZED")

    directory = events_path(root)
    directory.mkdir(parents=True, exist_ok=True)
    lock_path = directory.parent / LOCK_FILE
    lock_path.touch(exist_ok=True)
    with lock_path.open("a+") as lock:
        _acquire_local_lock(lock)
        try:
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
                    receipt_event_id=None
                    if receipt_event is None
                    else batch[2]["event_id"],
                ):
                    raise GraphError("INITIALIZATION_RECOVERY_INPUT_MISMATCH")
                return recovered
            if _ledger_has_event_files(root):
                graph = load_graph(root)
                actual_project = next(
                    (
                        event
                        for event in graph.events.values()
                        if event["event_type"] == "project_registered"
                    ),
                    None,
                )
                actual_repository = next(
                    (
                        event
                        for event in graph.events.values()
                        if event["event_type"] == "repository_registered"
                    ),
                    None,
                )
                # A caller carrying a receipt asserted `GENESIS`, so an
                # already-initialized ledger is a lost race and never an
                # idempotent repeat: returning the existing genesis would
                # report success for a receipt nobody wrote.
                if (
                    receipt_event is None
                    and actual_project
                    and actual_repository
                    and _same_event(actual_project, expected_project)
                    and _same_event(actual_repository, expected_repository)
                ):
                    return [actual_project, actual_repository]
                raise GraphError("LEDGER_ALREADY_INITIALIZED")
            transaction = {
                "schema": "review-lineage/v4-initialization",
                "events": batch,
            }
            transaction["digest"] = sha256(
                {
                    "schema": transaction["schema"],
                    "events": transaction["events"],
                }
            )
            write_atomic_json(initialization_transaction_path(root), transaction)
            committed = _recover_initialization_locked(root)
            assert committed is not None
            if postflight is not None:
                try:
                    postflight()
                except BaseException:
                    _abort_initialization(root, committed)
                    raise
            return committed
        finally:
            _release_local_lock(lock)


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
    """Register a project and its repository as one recoverable transaction."""

    events = _initialize_ledger(
        root,
        project_id=project_id,
        project_key=project_key,
        repo_id=repo_id,
        repo_key=repo_key,
        initial_ref_set=initial_ref_set,
        initiative_id=initiative_id,
        receipt_event=None,
        postflight=None,
    )
    return events[0], events[1]


def init_ledger_with_receipt(
    root: Path | str,
    *,
    project_id: str,
    project_key: str,
    repo_id: str,
    repo_key: str,
    initial_ref_set: list[dict[str, Any]],
    receipt_event: dict[str, Any],
    initiative_id: str | None = None,
    postflight: Callable[[], None] | None = None,
) -> list[dict[str, Any]]:
    """Commit a genesis and the receipt that depends on it in one transaction.

    ``init_ledger`` followed by a separate append was two transactions with the
    lock released between them: a competitor landing in that gap made the second
    append raise :class:`StaleGraphHead` while ``project_registered`` and
    ``repository_registered`` stayed on disk, and on an append-only ledger the
    recovery was manual.  Journaling all three together removes the gap; the
    journal is replayable, so an interruption *inside* the batch is completed by
    ``recover`` rather than leaving a receipt without its genesis.

    Returns the committed events in chain order, the receipt last.
    """

    return _initialize_ledger(
        root,
        project_id=project_id,
        project_key=project_key,
        repo_id=repo_id,
        repo_key=repo_key,
        initial_ref_set=initial_ref_set,
        initiative_id=initiative_id,
        receipt_event=receipt_event,
        postflight=postflight,
    )


def write_unchecked_event(root: Path | str, event: dict[str, Any]) -> dict[str, Any]:
    """Test helper for simulating independently-created worktree branches.

    Production code uses :func:`append_event`; tests use this helper only to
    model what happens after two valid event files from different worktrees are
    merged into the same repository.

    **Unchecked includes both clock checks, deliberately.**  Neither
    :func:`_require_recorded_at_not_before_parents` nor
    :func:`_require_recorded_at_not_ahead_of_writer_clock` runs here, because the
    states they refuse are exactly the states this helper exists to reproduce: a
    hand-authored event file carrying a stamp the writer never generated is how
    both the recorded inversions and the future-stamped head arrived, and a test
    that cannot build one cannot prove the refusal works.  Nothing in production
    reaches this path, and
    ``tests/test_lineage_v4_hardening.py`` asserts that containment.
    """

    sealed = seal_event(event, event.get("parents", []))
    if _sidecar_is_active(root):
        try:
            publish_sidecar_events(root, [sealed])
        except SidecarError as exc:
            raise LedgerError(str(exc)) from exc
        return sealed
    _write_event_file(events_path(root), sealed)
    return sealed


# The module's public surface, including the `schema` names re-exported through
# it.  Listed explicitly because this module is the package's one import site
# for the V4 vocabulary, and an import that exists only to be re-exported has to
# say so somewhere.
__all__ = [
    "CARRY_FORWARD_OPERATIONS",
    "CASE_KIND_BY_ARTIFACT_TYPE",
    "CASE_OPENING_ARTIFACT_TYPES",
    "EVENTS_DIRECTORY",
    "GENESIS",
    "GUIDE_SOURCE_ARTIFACT_TYPES",
    "INITIALIZATION_BATCH_TYPES",
    "INITIALIZATION_TRANSACTION_FILE",
    "LOCK_FILE",
    "OBSERVING_RUN_TYPES",
    "PROVENANCE_EVENT_WRITERS",
    "RECORDED_AT_FUTURE_TOLERANCE",
    "RFC3339_PATTERN",
    "ROOT_BOOTSTRAP_SOURCE_KINDS",
    "SCHEMA",
    "VERIFIED_OUTCOMES",
    "Graph",
    "GraphError",
    "LedgerError",
    "StaleGraphHead",
    "append_artifact_binding_correction_batch",
    "append_event",
    "append_lifecycle_event",
    "append_verification_batch",
    "build_graph",
    "canonical_json",
    "event_filename",
    "events_path",
    "finalize_pipeline_artifact",
    "finalize_pipeline_verification_batch",
    "graph_heads",
    "heads_carried_into",
    "init_ledger",
    "init_ledger_with_receipt",
    "initialization_transaction_path",
    "load_graph",
    "normalize_heads",
    "prepare_pipeline_settlement",
    "recover_initialization",
    "recover_verification_batch",
    "ref_set_is_current_or_carried_forward",
    "ref_set_matches_current",
    "ref_sets_equal",
    "register_finalized_artifact",
    "reject_dynamic",
    "require_id",
    "require_immutable_ref",
    "require_string",
    "revision_key",
    "seal_event",
    "sha256",
    "utc_now",
    "validate_digest",
    "validate_document_ref",
    "validate_envelope",
    "validate_ref_set",
    "validate_root_bootstrap",
    "verify_finalized_artifact",
    "verification_batch_transaction_path",
    "write_atomic_json",
    "write_unchecked_event",
]
