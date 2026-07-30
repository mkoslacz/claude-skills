"""Disposable, opt-in profiling support for the V4 lineage public surface.

This module deliberately sits beside the protocol rather than inside the normal
CLI.  It derives its command census from :data:`lineage.cli.SUBCOMMAND_HANDLERS`
and exposes the fixed, explicitly classified contract that a later measurement
runner uses.  A new dispatcher command therefore cannot silently disappear from
the routine suite.
"""

from __future__ import annotations

import cProfile
import contextlib
import hashlib
import json
import math
import os
import platform
import re
import shutil
import statistics
import sys
import tempfile
import time
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Literal

from . import model as model_module
from .cli import SUBCOMMAND_HANDLERS
from .ingress import (
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
    ingest_review,
    review_case_fingerprint,
)
from .linter import lint
from .model import (
    LedgerError,
    StaleGraphHead,
    append_integration_event,
    append_lifecycle_event,
    append_verification_batch,
    append_verification_event,
    graph_heads,
    init_ledger,
    load_graph,
    register_finalized_artifact,
    sha256,
    verify_finalized_artifact,
    write_unchecked_event,
)
from .profile_instrumentation import StageCollector, collecting
from .projection import project_cases
from .active_planning import ACTIVE_PLANNING_SCHEMA, project_active_planning_set
from .resolver import VALID_FLOWS, resolve
from .schema import (
    INACTIVE_OUTCOMES,
    heads_carried_into,
    ref_sets_equal,
    validate_ref_set,
)
from .snapshot import create_snapshot, file_digest, verify_snapshot


PROFILE_SCHEMA = "lineage-profile/v1"
PROFILE_OBSERVATION_SCHEMA = "lineage-profile-observation/v1"
DEFAULT_LINEAR_EVENT_COUNT = 512
MIN_LINEAR_EVENT_COUNT = 6
# The real-shape fixture is deliberately independent from the scalable linear
# fixture.  The latter remains useful for a cheap growth curve, while this one
# preserves the topology observed during the throughput investigation.
REAL_SHAPE_EVENT_COUNT = 664
REAL_SHAPE_HEAD_MOVEMENT_COUNT = 61
REAL_SHAPE_PRE_NON_CARRY_MOVES = 54
REAL_SHAPE_NON_CARRY_OPERATIONS = ("revert", "rollback", "override")
# Three observations of the original ref are enough to prove repeat carry
# semantics.  Making one observation per movement turns fixture replay into an
# artificial quadratic workload before the graph engine is optimized.
REAL_SHAPE_CARRIED_OBSERVATION_COUNT = 3
MAX_OBSERVATION_BYTES = 256 * 1024
MAX_OBSERVATION_COMMAND_PARTS = 64
MAX_OBSERVATION_COMMAND_PART_BYTES = 512
MAX_OBSERVATION_OPERATIONS = 64
MAX_OBSERVATION_STAGES_PER_OPERATION = 64

OperationKind = Literal["read", "write"]
OperationGroup = Literal["routine", "recovery"]


@dataclass(frozen=True)
class CommandClassification:
    """One public dispatcher command's deliberate profiling disposition."""

    command: str
    group: OperationGroup
    reason: str | None = None


@dataclass(frozen=True)
class OperationSpec:
    """Measurement contract for one normal public operation or its variant."""

    operation_id: str
    command: str | None
    kind: OperationKind
    scenario: str
    expected_status: str
    event_delta: int
    stages: tuple[str, ...]
    public_api: str


# The key set is intentionally checked against the live dispatcher below.  This
# is a classification, not a second hand-maintained command inventory: adding a
# command to ``lineage.cli`` makes the check fail until its normal/recovery
# disposition is consciously named here.
COMMAND_CLASSIFICATIONS: dict[str, CommandClassification] = {
    "init": CommandClassification(
        "init",
        "recovery",
        "Standalone genesis is a recovery escape hatch; normal roots use ingest-review.",
    ),
    "recover-init": CommandClassification(
        "recover-init",
        "recovery",
        "Completes only an interrupted initialization transaction.",
    ),
    "recover-verification-batch": CommandClassification(
        "recover-verification-batch",
        "recovery",
        "Completes only the durable fixed verification batch.",
    ),
    "snapshot": CommandClassification("snapshot", "routine"),
    "verify-snapshot": CommandClassification("verify-snapshot", "routine"),
    "append": CommandClassification("append", "routine"),
    "record-integration": CommandClassification("record-integration", "routine"),
    "register-artifact": CommandClassification("register-artifact", "routine"),
    "verify-artifact": CommandClassification("verify-artifact", "routine"),
    "ingest-review": CommandClassification("ingest-review", "routine"),
    "ingest-proposal": CommandClassification("ingest-proposal", "routine"),
    "ingest-findings": CommandClassification("ingest-findings", "routine"),
    "ingest-merged-review": CommandClassification("ingest-merged-review", "routine"),
    "legacy-bootstrap-preflight": CommandClassification(
        "legacy-bootstrap-preflight",
        "recovery",
        "Prepares the one archive-to-fresh-root recovery route.",
    ),
    "bootstrap-legacy-ledger": CommandClassification(
        "bootstrap-legacy-ledger",
        "recovery",
        "Archives an incompatible legacy ledger and changes roots.",
    ),
    "recover-legacy-bootstrap": CommandClassification(
        "recover-legacy-bootstrap",
        "recovery",
        "Completes only the recorded legacy cutover journal.",
    ),
    "verify-legacy-archive": CommandClassification(
        "verify-legacy-archive",
        "recovery",
        "Checks an archive-only legacy receipt, not normal pipeline work.",
    ),
    "legacy-detached-verify-preflight": CommandClassification(
        "legacy-detached-verify-preflight",
        "recovery",
        "Read-only assessment of a byte-pinned pre-hardening guide after cutover.",
    ),
    "impl-verify-record": CommandClassification("impl-verify-record", "routine"),
    "impl-verify-batch": CommandClassification("impl-verify-batch", "routine"),
    "resolve": CommandClassification("resolve", "routine"),
    "project-cases": CommandClassification("project-cases", "routine"),
    "active-planning-set": CommandClassification("active-planning-set", "routine"),
    "lint": CommandClassification("lint", "routine"),
}


# Every stage is named up front.  A sample only reports stages that actually
# executed; it never manufactures a zero for a path it did not take.
READ_STAGES = (
    "event.discovery",
    "event.bytes",
    "event.json",
    "event.validation",
    "event.replay",
)
DOCUMENT_STAGES = ("document.hash", "document.findings_parse")
SNAPSHOT_STAGES = ("snapshot.walk", "snapshot.hash")
WRITER_STAGES = (
    "request.checks",
    "writer.lock_wait",
    "writer.head_cas",
    "writer.candidate_replay",
    "writer.atomic_write_fsync",
)
INGRESS_STAGES = (
    "ingress.preflight",
    "ingress.postflight",
    "ingress.result_projection",
)


def _operation(
    operation_id: str,
    command: str | None,
    kind: OperationKind,
    scenario: str,
    expected_status: str,
    event_delta: int,
    stages: Iterable[str],
    public_api: str,
) -> OperationSpec:
    return OperationSpec(
        operation_id=operation_id,
        command=command,
        kind=kind,
        scenario=scenario,
        expected_status=expected_status,
        event_delta=event_delta,
        stages=tuple(stages),
        public_api=public_api,
    )


# Variants are intentionally separate rows when their public contract differs:
# a one-case projection still replays today, both findings admission forms read
# different inputs, and each resolver flow owns a distinct preflight.
ROUTINE_OPERATIONS: tuple[OperationSpec, ...] = (
    _operation(
        "load-graph",
        None,
        "read",
        "real-shape",
        "complete",
        0,
        READ_STAGES,
        "lineage.model.load_graph",
    ),
    _operation(
        "load-graph-branch-reconcile",
        None,
        "read",
        "branch-reconcile",
        "complete",
        0,
        READ_STAGES,
        "lineage.model.load_graph",
    ),
    _operation(
        "load-graph-multirepo",
        None,
        "read",
        "multirepo",
        "complete",
        0,
        READ_STAGES,
        "lineage.model.load_graph",
    ),
    _operation(
        "graph-heads",
        None,
        "read",
        "real-shape",
        "complete",
        0,
        READ_STAGES,
        "lineage.model.graph_heads",
    ),
    _operation(
        "snapshot-create",
        "snapshot",
        "read",
        "real-shape",
        "complete",
        0,
        SNAPSHOT_STAGES,
        "lineage.snapshot.create_snapshot",
    ),
    _operation(
        "snapshot-verify",
        "verify-snapshot",
        "read",
        "real-shape",
        "complete",
        0,
        SNAPSHOT_STAGES,
        "lineage.snapshot.verify_snapshot",
    ),
    _operation(
        "lint-document-heavy",
        "lint",
        "read",
        "real-shape",
        "complete",
        0,
        (*READ_STAGES, *DOCUMENT_STAGES),
        "lineage.linter.lint",
    ),
    _operation(
        "project-cases-all",
        "project-cases",
        "read",
        "real-shape",
        "complete",
        0,
        READ_STAGES,
        "lineage.projection.project_cases",
    ),
    _operation(
        "project-cases-one",
        "project-cases",
        "read",
        "real-shape",
        "complete",
        0,
        READ_STAGES,
        "lineage.projection.project_cases",
    ),
    _operation(
        "active-planning-set",
        "active-planning-set",
        "read",
        "wide",
        "complete",
        0,
        READ_STAGES,
        "lineage.active_planning.project_active_planning_set",
    ),
    _operation(
        "resolve-root-review",
        "resolve",
        "read",
        "fresh-root",
        "complete",
        0,
        ("request.checks",),
        "lineage.resolver.resolve",
    ),
    _operation(
        "resolve-merge-reviews",
        "resolve",
        "read",
        "document-heavy",
        "complete",
        0,
        ("request.checks", *READ_STAGES, *DOCUMENT_STAGES),
        "lineage.resolver.resolve",
    ),
    _operation(
        "resolve-impl-guide",
        "resolve",
        "read",
        "real-shape",
        "complete",
        0,
        ("request.checks", *READ_STAGES),
        "lineage.resolver.resolve",
    ),
    _operation(
        "resolve-start-impl",
        "resolve",
        "read",
        "real-shape",
        "complete",
        0,
        ("request.checks", *READ_STAGES),
        "lineage.resolver.resolve",
    ),
    _operation(
        "resolve-impl-verify",
        "resolve",
        "read",
        "real-shape",
        "complete",
        0,
        ("request.checks", *READ_STAGES),
        "lineage.resolver.resolve",
    ),
    _operation(
        "resolve-redo-code-review",
        "resolve",
        "read",
        "document-heavy",
        "complete",
        0,
        ("request.checks", *READ_STAGES),
        "lineage.resolver.resolve",
    ),
    _operation(
        "verify-artifact",
        "verify-artifact",
        "read",
        "document-heavy",
        "complete",
        0,
        (*READ_STAGES, "document.hash"),
        "lineage.model.verify_finalized_artifact",
    ),
    _operation(
        "append",
        "append",
        "write",
        "real-shape",
        "complete",
        1,
        WRITER_STAGES,
        "lineage.model.append_lifecycle_event",
    ),
    _operation(
        "append-conflict",
        "append",
        "write",
        "linear",
        "stale",
        1,
        WRITER_STAGES,
        "lineage.model.append_lifecycle_event",
    ),
    _operation(
        "record-integration",
        "record-integration",
        "write",
        "retry-regression",
        "complete",
        1,
        (*WRITER_STAGES, "document.hash"),
        "lineage.model.append_integration_event",
    ),
    _operation(
        "register-artifact",
        "register-artifact",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, "document.hash"),
        "lineage.model.register_finalized_artifact",
    ),
    _operation(
        "impl-verify-record",
        "impl-verify-record",
        "write",
        "real-shape",
        "complete",
        1,
        WRITER_STAGES,
        "lineage.model.append_verification_event",
    ),
    _operation(
        "impl-verify-batch",
        "impl-verify-batch",
        "write",
        "real-shape",
        "complete",
        4,
        (*WRITER_STAGES, "document.hash"),
        "lineage.model.append_verification_batch",
    ),
    _operation(
        "ingest-review-fresh",
        "ingest-review",
        "write",
        "fresh-root",
        "complete",
        3,
        (*INGRESS_STAGES, *DOCUMENT_STAGES, *SNAPSHOT_STAGES),
        "lineage.ingress.ingest_review",
    ),
    _operation(
        "ingest-review-existing",
        "ingest-review",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, *INGRESS_STAGES, *DOCUMENT_STAGES),
        "lineage.ingress.ingest_review",
    ),
    _operation(
        "ingest-proposal",
        "ingest-proposal",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, *INGRESS_STAGES, "document.hash"),
        "lineage.ingress.ingest_proposal",
    ),
    _operation(
        "ingest-findings-request",
        "ingest-findings",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, *INGRESS_STAGES),
        "lineage.ingress.ingest_findings",
    ),
    _operation(
        "ingest-findings-document",
        "ingest-findings",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, *INGRESS_STAGES, *DOCUMENT_STAGES),
        "lineage.ingress.ingest_findings",
    ),
    _operation(
        "ingest-merged-review",
        "ingest-merged-review",
        "write",
        "document-heavy",
        "complete",
        1,
        (*WRITER_STAGES, *INGRESS_STAGES, *DOCUMENT_STAGES),
        "lineage.ingress.ingest_merged_review",
    ),
)


RESOLVER_OPERATION_IDS = {
    "root-review": "resolve-root-review",
    "merge-reviews": "resolve-merge-reviews",
    "impl-guide": "resolve-impl-guide",
    "start-impl": "resolve-start-impl",
    "impl-verify": "resolve-impl-verify",
    "redo-code-review": "resolve-redo-code-review",
}


_SKILL_COMMAND = re.compile(r"(?:^|\s)(?:references/)?lineage-v4\.py\s+([a-z][a-z-]*)")


def scan_skill_command_sites(root: Path | str) -> dict[str, tuple[str, ...]]:
    """Return actual V4 CLI command sites under every real skill document."""

    root_path = Path(root)
    sites: dict[str, set[str]] = defaultdict(set)
    for skill in sorted(root_path.glob("*/SKILL.md")):
        try:
            text = skill.read_text(encoding="utf-8")
        except OSError:
            continue
        for command in _SKILL_COMMAND.findall(text):
            sites[command].add(skill.relative_to(root_path).as_posix())
    return {command: tuple(sorted(paths)) for command, paths in sorted(sites.items())}


def dispatcher_partition(
    handlers: Mapping[str, Callable[..., object]] = SUBCOMMAND_HANDLERS,
    classifications: Mapping[str, CommandClassification] = COMMAND_CLASSIFICATIONS,
) -> dict[str, tuple[CommandClassification, ...]]:
    """Validate and return the dispatcher-derived routine/recovery partition."""

    dispatcher = set(handlers)
    classified = set(classifications)
    missing = sorted(dispatcher - classified)
    extra = sorted(classified - dispatcher)
    if missing or extra:
        details = []
        if missing:
            details.append("UNCLASSIFIED_DISPATCHER_COMMANDS:" + ",".join(missing))
        if extra:
            details.append("NONDISPATCHER_CLASSIFICATIONS:" + ",".join(extra))
        raise ValueError(";".join(details))
    for command, classification in classifications.items():
        if classification.command != command:
            raise ValueError(f"CLASSIFICATION_KEY_MISMATCH:{command}")
        if classification.group == "recovery" and not classification.reason:
            raise ValueError(f"RECOVERY_REASON_REQUIRED:{command}")
    return {
        group: tuple(
            classifications[command]
            for command in sorted(dispatcher)
            if classifications[command].group == group
        )
        for group in ("routine", "recovery")
    }


def validate_registry(
    handlers: Mapping[str, Callable[..., object]] = SUBCOMMAND_HANDLERS,
    classifications: Mapping[str, CommandClassification] = COMMAND_CLASSIFICATIONS,
    operations: Iterable[OperationSpec] = ROUTINE_OPERATIONS,
) -> None:
    """Fail closed when dispatcher, classification, or routine rows drift."""

    partition = dispatcher_partition(handlers, classifications)
    rows = tuple(operations)
    ids = [row.operation_id for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("DUPLICATE_PROFILE_OPERATION_ID")
    routine_commands = {item.command for item in partition["routine"]}
    covered_commands = {row.command for row in rows if row.command is not None}
    missing_rows = sorted(routine_commands - covered_commands)
    recovery_rows = sorted(
        row.command
        for row in rows
        if row.command is not None and row.command not in routine_commands
    )
    if missing_rows:
        raise ValueError(
            "ROUTINE_COMMAND_WITHOUT_PROFILE_ROW:" + ",".join(missing_rows)
        )
    if recovery_rows:
        raise ValueError("RECOVERY_COMMAND_IN_ROUTINE_SUITE:" + ",".join(recovery_rows))
    if set(VALID_FLOWS) != set(RESOLVER_OPERATION_IDS):
        raise ValueError("RESOLVER_FLOW_CENSUS_MISMATCH")
    present_ids = set(ids)
    missing_flows = sorted(set(RESOLVER_OPERATION_IDS.values()) - present_ids)
    if missing_flows:
        raise ValueError("RESOLVER_FLOW_WITHOUT_PROFILE_ROW:" + ",".join(missing_flows))
    for row in rows:
        if row.event_delta < 0:
            raise ValueError(f"INVALID_EVENT_DELTA:{row.operation_id}")
        if not row.stages:
            raise ValueError(f"PROFILE_STAGES_REQUIRED:{row.operation_id}")
        if not row.public_api:
            raise ValueError(f"PUBLIC_API_REQUIRED:{row.operation_id}")


def profile_census(root: Path | str) -> dict[str, object]:
    """Produce the serialisable census consumed by the diagnostic report."""

    validate_registry()
    partition = dispatcher_partition()
    sites = scan_skill_command_sites(root)
    unknown_sites = sorted(set(sites) - set(SUBCOMMAND_HANDLERS))
    if unknown_sites:
        raise ValueError("UNKNOWN_SKILL_COMMAND_SITE:" + ",".join(unknown_sites))
    return {
        "dispatcher_commands": sorted(SUBCOMMAND_HANDLERS),
        "routine": [
            {"command": item.command, "skill_sites": list(sites.get(item.command, ()))}
            for item in partition["routine"]
        ],
        "recovery": [
            {
                "command": item.command,
                "reason": item.reason,
                "skill_sites": list(sites.get(item.command, ())),
            }
            for item in partition["recovery"]
        ],
        "unreferenced_skill_commands": sorted(set(SUBCOMMAND_HANDLERS) - set(sites)),
        "operation_ids": [row.operation_id for row in ROUTINE_OPERATIONS],
    }


PROFILE_TEMPLATE_SCHEMA = "lineage-profile-template/v1"
_PROJECT_ID = "project-lineage-profile"
_PROJECT_KEY = "github.com/example/lineage-profile"
_PRIMARY_REPO_ID = "repo-lineage-profile"
_PRIMARY_REPO_KEY = "github.com/example/lineage-profile"
_PRIMARY_COMPONENT = "toolkit"
_STATIC_FIXTURE_ROOT = (
    Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "lineage-profile"
)


def _raw_digest(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _normalised_template_manifest(root: Path) -> dict[str, Any]:
    """Hash every ledger and Markdown document byte in a deterministic order."""

    entries: list[dict[str, Any]] = []
    for relative_root in (Path(".review-lineage"), Path("docs")):
        directory = root / relative_root
        if not directory.exists():
            continue
        for path in sorted(
            candidate for candidate in directory.rglob("*") if candidate.is_file()
        ):
            data = path.read_bytes()
            entries.append(
                {
                    "path": path.relative_to(root).as_posix(),
                    "bytes": len(data),
                    "digest": _raw_digest(data),
                }
            )
    core = {"schema": PROFILE_TEMPLATE_SCHEMA, "entries": entries}
    return {
        **core,
        "digest": _raw_digest(
            json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ),
    }


def _shape_counts(root: Path) -> dict[str, int]:
    """Describe a materialised template without treating generated timings as data."""

    manifest = _normalised_template_manifest(root)
    event_entries = [
        entry
        for entry in manifest["entries"]
        if entry["path"].startswith(".review-lineage/")
    ]
    document_entries = [
        entry for entry in manifest["entries"] if entry["path"].startswith("docs/")
    ]
    try:
        graph = load_graph(root)
    except LedgerError:
        return {
            "events": 0,
            "event_bytes": sum(entry["bytes"] for entry in event_entries),
            "documents": len(document_entries),
            "document_bytes": sum(entry["bytes"] for entry in document_entries),
            "artifacts": 0,
            "cases": 0,
            "observations": 0,
            "attempts": 0,
        }
    return {
        "events": len(graph.events),
        "event_bytes": sum(entry["bytes"] for entry in event_entries),
        "documents": len(document_entries),
        "document_bytes": sum(entry["bytes"] for entry in document_entries),
        "artifacts": len(graph.artifacts),
        "cases": len(graph.cases),
        "observations": len(graph.observations),
        "attempts": len(graph.attempts),
    }


@dataclass(frozen=True)
class ShapeTemplate:
    """An immutable, deterministic source for read samples and writer copies."""

    name: str
    root: Path
    manifest: dict[str, Any]
    counts: dict[str, int]
    metadata: dict[str, Any]


@contextlib.contextmanager
def _frozen_construction_clock() -> Iterator[None]:
    """Make fixture event identity independent of the host clock."""

    previous = model_module.utc_now
    model_module.utc_now = lambda: "2025-01-01T00:00:00Z"
    try:
        yield
    finally:
        model_module.utc_now = previous


class _FixtureBuilder:
    """Deterministic V4 template builder using normal graph APIs for fixtures."""

    def __init__(self, root: Path, name: str, *, fresh: bool = False) -> None:
        self.root = root
        self.name = name
        self.fresh = fresh
        self.root.mkdir(parents=True, exist_ok=True)
        # Even the intentionally uninitialized root has ledger-owned bytes in
        # its manifest.  The marker is outside every snapshot by protocol
        # default and does not make a graph exist; it lets one manifest contract
        # cover both GENESIS and initialized shapes without treating docs alone
        # as fixture identity.
        fixture_metadata = self.root / ".review-lineage" / "profile-template.json"
        fixture_metadata.parent.mkdir()
        fixture_metadata.write_text(
            json.dumps(
                {"schema": PROFILE_TEMPLATE_SCHEMA, "shape": name}, sort_keys=True
            )
            + "\n",
            encoding="utf-8",
        )
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self._write_documents()
        self.snapshot = create_snapshot(
            self.root,
            repo_id=_PRIMARY_REPO_ID,
            repo_key=_PRIMARY_REPO_KEY,
            component=_PRIMARY_COMPONENT,
        )
        self.refs = self.snapshot["ref_set"]
        self.project = {
            "project_id": _PROJECT_ID,
            "project_key": _PROJECT_KEY,
        }
        self.event_number = 1
        self.artifacts: dict[str, str] = {}
        self.runs: dict[str, str] = {}
        self.cases: dict[str, str] = {}
        self.attempts: dict[str, str] = {}
        if not fresh:
            with _frozen_construction_clock():
                init_ledger(
                    self.root,
                    project_id=_PROJECT_ID,
                    project_key=_PROJECT_KEY,
                    repo_id=_PRIMARY_REPO_ID,
                    repo_key=_PRIMARY_REPO_KEY,
                    initial_ref_set=self.refs,
                )

    def _write_documents(self) -> None:
        (self.root / "README.md").write_text("# Profile fixture\n", encoding="utf-8")
        documents = {
            "review-one.md": (
                "# Profile review one\n\n## Findings\n\n"
                "| # | Type | Severity | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|\n"
                "| 1 | defect | low | lineage/model.py | Replay is measured | Attribute phases |\n"
            ),
            "review-two.md": (
                "# Profile review two\n\n## Findings\n\n"
                "| # | Type | Severity | Location | Problem | Recommendation |\n"
                "|---|---|---|---|---|---|\n"
                "| 1 | defect | low | lineage/linter.py | Document scan is measured | Keep bytes visible |\n"
            ),
            "active-companion.md": "# Profile active-planning companion\n",
            "guide.md": "# Profile implementation guide\n",
            "integration-receipt.md": "# Profile integration receipt\n",
            "verification-report.md": "# Profile verification report\n",
            "register-artifact.md": "# Profile registered artifact\n",
            "ingest-existing.md": "# Profile existing review\n",
            "proposal.md": "# Profile proposal\n",
            "merged-review.md": "# Profile merged review\n",
        }
        for filename, contents in documents.items():
            (self.docs / filename).write_text(contents, encoding="utf-8")

    @property
    def primary_ref(self) -> dict[str, str]:
        return self.refs[0]

    def document_ref(self, filename: str) -> str:
        return f"repo:{_PRIMARY_REPO_KEY}@{self.primary_ref['content_digest']}:docs/{filename}"

    def document_path(self, filename: str) -> Path:
        return self.docs / filename

    def _timestamp(self) -> str:
        value = datetime(2025, 1, 1, tzinfo=UTC) + timedelta(seconds=self.event_number)
        return value.isoformat().replace("+00:00", "Z")

    def event(
        self,
        label: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return {
            "event_id": f"evt-profile-{self.name}-{label}",
            "event_type": event_type,
            "project": self.project,
            "scope": scope
            if scope is not None
            else [{"repo_id": _PRIMARY_REPO_ID, "component": _PRIMARY_COMPONENT}],
            "payload": payload,
            "recorded_at": self._timestamp(),
        }

    def append(
        self,
        label: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        scope: list[dict[str, str]] | None = None,
        artifact_file: Path | None = None,
    ) -> dict[str, Any]:
        event = self.event(label, event_type, payload, scope=scope)
        expected_heads = graph_heads(self.root)
        if event_type == "artifact_registered":
            if artifact_file is None:
                raise AssertionError("PROFILE_FIXTURE_ARTIFACT_FILE_REQUIRED")
            appended = register_finalized_artifact(
                self.root, event, expected_heads, artifact_file
            )
        else:
            appended = append_lifecycle_event(self.root, event, expected_heads)
        # ``append_fixture`` deliberately bypasses replay while it builds the
        # large disposable topology.  Checked events may be interleaved with
        # those fixture events (notably attempt progress between two attempts),
        # so keep its causal cursor on every successful checked append as well.
        # This remains fixture-only bookkeeping; production attempts still use
        # their dedicated guide-bound writer.
        self._fixture_head = appended["event_id"]
        self.event_number += 1
        return appended

    def append_fixture(
        self,
        label: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        """Append one deterministic fixture event without replaying every prefix.

        This is intentionally narrower than the production writer: the profile
        builder owns a disposable root, fixes every event timestamp, and seals a
        single causal chain before asking :func:`load_graph` to validate the
        complete ledger.  Constructing a 664-event test fixture through the
        production CAS writer would replay every prefix and turn fixture setup
        itself into the measurement.  No checked-in ledger is read or copied.
        """

        previous = getattr(self, "_fixture_head", None)
        if previous is None:
            heads = graph_heads(self.root)
            if len(heads) != 1:
                raise AssertionError("PROFILE_FIXTURE_REQUIRES_ONE_HEAD")
            previous = heads[0]
        event = self.event(label, event_type, payload, scope=scope)
        event["parents"] = [previous]
        appended = write_unchecked_event(self.root, event)
        self._fixture_head = appended["event_id"]
        self.event_number += 1
        return appended

    def add_review(self, label: str, filename: str) -> tuple[str, str, str, str]:
        run_id = f"run-profile-{self.name}-{label}"
        artifact_id = f"artifact-profile-{self.name}-{label}"
        case_id = f"case-profile-{self.name}-{label}"
        observation_id = f"observation-profile-{self.name}-{label}"
        self.append(
            f"{label}-run",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "review",
                "ref_set": self.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        )
        self.append(
            f"{label}-artifact",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "review",
                "document_ref": self.document_ref(filename),
                "content_digest": file_digest(self.document_path(filename)),
                "ref_set": self.refs,
                "run_id": run_id,
                "based_on": [],
            },
            artifact_file=self.document_path(filename),
        )
        self.append(
            f"{label}-case",
            "case_opened",
            {
                "case_id": case_id,
                "fingerprint": sha256({"fixture": self.name, "case": label}),
                "title": f"Profile fixture {self.name} {label}",
                "kind": "defect",
                "history_incomplete": False,
            },
        )
        self.append(
            f"{label}-observation",
            "observation_recorded",
            {
                "observation_id": observation_id,
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": "open",
                "ref_set": self.refs,
            },
        )
        self.runs[label] = run_id
        self.artifacts[label] = artifact_id
        self.cases[label] = case_id
        return run_id, artifact_id, case_id, observation_id

    def add_extra_case(self, label: str, artifact_label: str) -> str:
        case_id = f"case-profile-{self.name}-{label}"
        observation_id = f"observation-profile-{self.name}-{label}"
        self.append(
            f"{label}-case",
            "case_opened",
            {
                "case_id": case_id,
                "fingerprint": sha256({"fixture": self.name, "case": label}),
                "title": f"Profile fixture {self.name} {label}",
                "kind": "defect",
                "history_incomplete": False,
            },
        )
        self.append(
            f"{label}-observation",
            "observation_recorded",
            {
                "observation_id": observation_id,
                "artifact_id": self.artifacts[artifact_label],
                "run_id": self.runs[artifact_label],
                "case_id": case_id,
                "status": "open",
                "ref_set": self.refs,
            },
        )
        self.cases[label] = case_id
        return case_id

    def add_guide(
        self, label: str, case_labels: list[str], source_labels: list[str]
    ) -> tuple[str, str]:
        run_id = f"run-profile-{self.name}-{label}"
        artifact_id = f"artifact-profile-{self.name}-{label}"
        source_ids = [self.artifacts[item] for item in source_labels]
        self.append(
            f"{label}-run",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "planning",
                "ref_set": self.refs,
                "input_artifact_ids": source_ids,
                "status": "completed",
            },
        )
        self.append(
            f"{label}-artifact",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "guide",
                "document_ref": self.document_ref("guide.md"),
                "content_digest": file_digest(self.document_path("guide.md")),
                "ref_set": self.refs,
                "run_id": run_id,
                "based_on": source_ids,
                "case_ids": [self.cases[item] for item in case_labels],
                "source_artifact_ids": source_ids,
            },
            artifact_file=self.document_path("guide.md"),
        )
        self.runs[label] = run_id
        self.artifacts[label] = artifact_id
        return run_id, artifact_id

    def add_attempt(
        self,
        label: str,
        guide_label: str,
        case_labels: list[str],
        *,
        work_state: str = "implemented",
    ) -> str:
        attempt_id = f"attempt-profile-{self.name}-{label}"
        case_ids = [self.cases[item] for item in case_labels]
        # Profiling fixtures intentionally model a historical attempt without a
        # real guide header; production `attempt_started` now enters only through
        # the guide-bound writer.  This disposable fixture path already writes
        # unchecked events for setup and is never a production authority route.
        self.append_fixture(
            f"{label}-started",
            "attempt_started",
            {
                "attempt_id": attempt_id,
                "guide_artifact_id": self.artifacts[guide_label],
                "case_ids": case_ids,
                "hypothesis_id": f"hypothesis-profile-{self.name}-{label}",
                "hypothesis_digest": sha256(
                    {"fixture": self.name, "hypothesis": label}
                ),
                "root_cause_digest": sha256(
                    {"fixture": self.name, "root_cause": label}
                ),
                "base_ref_set": self.refs,
                "head_ref_set": self.refs,
                "expected_head_set": self.refs,
            },
        )
        self.append(
            f"{label}-progress",
            "attempt_progressed",
            {
                "attempt_id": attempt_id,
                "case_ids": case_ids,
                "work_state": work_state,
                "result_ref_set": self.refs,
                "evidence_state": "unverified"
                if work_state == "implemented"
                else "failed",
                "evidence_digest": sha256({"fixture": self.name, "progress": label}),
            },
        )
        self.attempts[label] = attempt_id
        return attempt_id


class ProfileTemplates:
    """Own deterministic templates and issue isolated copies for writer rows."""

    def __init__(
        self,
        *,
        linear_event_count: int = DEFAULT_LINEAR_EVENT_COUNT,
        required_shapes: Iterable[str] | None = None,
    ) -> None:
        if (
            not isinstance(linear_event_count, int)
            or isinstance(linear_event_count, bool)
            or linear_event_count < MIN_LINEAR_EVENT_COUNT
        ):
            raise ValueError(
                f"PROFILE_LINEAR_EVENT_COUNT_MINIMUM:{MIN_LINEAR_EVENT_COUNT}"
            )
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-profile-")
        self.root = Path(self._temporary.name)
        self._templates: dict[str, ShapeTemplate] = {}
        self.linear_event_count = linear_event_count
        self.required_shapes = (
            frozenset(required_shapes) if required_shapes is not None else None
        )

    def __enter__(self) -> ProfileTemplates:
        self.materialize()
        return self

    def __exit__(self, _type: object, _value: object, _traceback: object) -> None:
        self.close()

    def close(self) -> None:
        self._temporary.cleanup()

    @property
    def templates(self) -> Mapping[str, ShapeTemplate]:
        return self._templates

    def materialize(self) -> None:
        if self._templates:
            return
        builders = {
            "fresh-root": self._build_fresh_root,
            "linear": self._build_linear,
            "real-shape": self._build_real_shape,
            "document-heavy": self._build_document_heavy,
            "wide": self._build_wide,
            "branch-reconcile": self._build_branch_reconcile,
            "multirepo": self._build_multirepo,
            "retry-regression": self._build_retry_regression,
        }
        selected = (
            set(builders) if self.required_shapes is None else self.required_shapes
        )
        unknown = sorted(selected - set(builders))
        if unknown:
            raise ValueError("UNKNOWN_PROFILE_TEMPLATE:" + ",".join(unknown))
        for name, build in builders.items():
            if name not in selected:
                continue
            root = self.root / "templates" / name
            metadata = build(root)
            manifest = _normalised_template_manifest(root)
            self._templates[name] = ShapeTemplate(
                name, root, manifest, _shape_counts(root), metadata
            )

    def copy_for_writer(self, name: str, sample: str) -> Path:
        template = self._templates[name]
        destination = self.root / "samples" / f"{name}-{sample}"
        shutil.copytree(template.root, destination)
        return destination

    def assert_unchanged(self, name: str) -> None:
        template = self._templates[name]
        actual = _normalised_template_manifest(template.root)
        if actual != template.manifest:
            raise AssertionError(f"PROFILE_TEMPLATE_MUTATED:{name}")

    @staticmethod
    def _base(root: Path, name: str, *, fresh: bool = False) -> _FixtureBuilder:
        return _FixtureBuilder(root, name, fresh=fresh)

    def _build_fresh_root(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "fresh-root", fresh=True)
        return {"snapshot": builder.snapshot, "refs": builder.refs}

    def _build_linear(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "linear")
        builder.add_review("one", "review-one.md")
        # Initialization plus the review receipt creates six events.  The
        # requested count is exact rather than a vague "extra history" knob,
        # so reports at different scales remain comparable.
        for number in range(1, self.linear_event_count - MIN_LINEAR_EVENT_COUNT + 1):
            builder.append(
                f"linear-run-{number}",
                "run_recorded",
                {
                    "run_id": f"run-profile-linear-history-{number}",
                    "run_type": "implementation",
                    "ref_set": builder.refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            )
        actual_event_count = _event_file_count(root)
        if actual_event_count != self.linear_event_count:
            raise AssertionError(
                f"PROFILE_LINEAR_EVENT_COUNT_MISMATCH:expected={self.linear_event_count};actual={actual_event_count}"
            )
        return {
            "snapshot": builder.snapshot,
            "refs": builder.refs,
            "review": builder.artifacts["one"],
            "linear_event_count": self.linear_event_count,
        }

    def _build_real_shape(self, root: Path) -> dict[str, Any]:
        """Deliberately left whole: materialise one causal throughput fixture.

        This is not a copy of the repository's ledger.  It is generated from
        stable IDs and hashes, then replayed through the normal reader.  Its
        shape deliberately contains two attempts, one completed verification,
        an unverified verification batch, explicit carry and non-carry head
        transitions, and repeated observations on a carried source ref. Those
        are the relationships that a simple long run-only ledger cannot
        exercise. The fixture's value is the ordering between those facts:
        extracting sequential phases would force opaque state bundles across
        helper boundaries and make that relationship harder to audit.
        ``run_and_artifact`` and ``record_integration`` already isolate the
        reusable receipt shapes; the surrounding sequence intentionally stays
        visible as one ledger narrative.
        """

        builder = self._base(root, "real-shape")
        initial_refs = builder.refs
        primary = builder.primary_ref

        def generated_ref(sequence: int) -> list[dict[str, str]]:
            def digest(kind: str) -> str:
                return _raw_digest(
                    f"lineage-profile-real-shape:{sequence}:{kind}".encode()
                )

            return [
                {
                    "repo_id": primary["repo_id"],
                    "component": primary["component"],
                    "head": digest("head"),
                    "tree": "tree:" + digest("tree"),
                    "content_digest": digest("content"),
                }
            ]

        def document_ref(refs: list[dict[str, str]], filename: str) -> str:
            return (
                f"repo:{_PRIMARY_REPO_KEY}@{refs[0]['content_digest']}:docs/{filename}"
            )

        def run_and_artifact(
            label: str,
            *,
            run_type: str,
            artifact_type: str,
            refs: list[dict[str, str]],
            filename: str,
            based_on: list[str] | None = None,
        ) -> tuple[str, str]:
            run_id = f"run-profile-real-shape-{label}"
            artifact_id = f"artifact-profile-real-shape-{label}"
            builder.append_fixture(
                f"{label}-run",
                "run_recorded",
                {
                    "run_id": run_id,
                    "run_type": run_type,
                    "ref_set": refs,
                    "input_artifact_ids": based_on or [],
                    "status": "completed",
                },
            )
            builder.append_fixture(
                f"{label}-artifact",
                "artifact_registered",
                {
                    "artifact_id": artifact_id,
                    "artifact_type": artifact_type,
                    "document_ref": document_ref(refs, filename),
                    "content_digest": file_digest(builder.document_path(filename)),
                    "ref_set": refs,
                    "run_id": run_id,
                    "based_on": based_on or [],
                },
            )
            return run_id, artifact_id

        def record_integration(
            movement: int,
            *,
            operation: str,
            expected_refs: list[dict[str, str]],
            result_refs: list[dict[str, str]],
            attempt_ids: list[str] | None = None,
            attempt_sources: list[dict[str, Any]] | None = None,
            case_ids: list[str] | None = None,
        ) -> None:
            """Record one movement with the same receipt shape as production.

            The non-carry operations deliberately move the code head without
            claiming a repaired case.  They model a revert/rollback/override
            boundary, not a synthetic implementation result.
            """

            proof_run, proof_artifact = run_and_artifact(
                f"integration-{movement:02d}",
                run_type="integration",
                artifact_type="integration_receipt",
                refs=result_refs,
                filename="integration-receipt.md",
            )
            payload: dict[str, Any] = {
                "operation": operation,
                "expected_head_set": expected_refs,
                "result_ref_set": result_refs,
                "attempt_ids": attempt_ids or [],
                "attempt_source_ref_sets": attempt_sources or [],
                "case_ids": case_ids or [],
                "integration_proof_run_id": proof_run,
                "integration_proof_artifact_id": proof_artifact,
                "integration_proof_digest": file_digest(
                    builder.document_path("integration-receipt.md")
                ),
            }
            if operation in REAL_SHAPE_NON_CARRY_OPERATIONS:
                payload["reason"] = (
                    "Profile fixture models an explicit non-carry head boundary."
                )
            builder.append_fixture(
                f"integration-{movement:02d}-recorded",
                "integration_recorded",
                payload,
            )

        review_run, review_artifact = run_and_artifact(
            "review",
            run_type="review",
            artifact_type="review",
            refs=initial_refs,
            filename="review-one.md",
        )
        verified_case = "case-profile-real-shape-verified"
        pending_case = "case-profile-real-shape-pending"
        for label, case_id in (("verified", verified_case), ("pending", pending_case)):
            builder.append_fixture(
                f"{label}-case",
                "case_opened",
                {
                    "case_id": case_id,
                    "fingerprint": sha256({"fixture": "real-shape", "case": label}),
                    "title": f"Profile real-shape {label} case",
                    "kind": "defect",
                    "history_incomplete": False,
                },
            )
            builder.append_fixture(
                f"{label}-initial-observation",
                "observation_recorded",
                {
                    "observation_id": f"observation-profile-real-shape-{label}-initial",
                    "artifact_id": review_artifact,
                    "run_id": review_run,
                    "case_id": case_id,
                    "status": "open",
                    "ref_set": initial_refs,
                },
            )

        guide_run = "run-profile-real-shape-guide"
        guide_artifact = "artifact-profile-real-shape-guide"
        builder.append_fixture(
            "guide-run",
            "run_recorded",
            {
                "run_id": guide_run,
                "run_type": "planning",
                "ref_set": initial_refs,
                "input_artifact_ids": [review_artifact],
                "status": "completed",
            },
        )
        builder.append_fixture(
            "guide-artifact",
            "artifact_registered",
            {
                "artifact_id": guide_artifact,
                "artifact_type": "guide",
                "document_ref": document_ref(initial_refs, "guide.md"),
                "content_digest": file_digest(builder.document_path("guide.md")),
                "ref_set": initial_refs,
                "run_id": guide_run,
                "based_on": [review_artifact],
                "case_ids": [verified_case, pending_case],
                "source_artifact_ids": [review_artifact],
            },
        )

        first_attempt = "attempt-profile-real-shape-verified"
        first_evidence = sha256({"fixture": "real-shape", "progress": "verified"})
        first_result = generated_ref(1)
        builder.append_fixture(
            "verified-attempt-started",
            "attempt_started",
            {
                "attempt_id": first_attempt,
                "guide_artifact_id": guide_artifact,
                "case_ids": [verified_case],
                "hypothesis_id": "hypothesis-profile-real-shape-verified",
                "hypothesis_digest": sha256(
                    {"fixture": "real-shape", "hypothesis": "verified"}
                ),
                "root_cause_digest": sha256(
                    {"fixture": "real-shape", "root-cause": "verified"}
                ),
                "base_ref_set": initial_refs,
                "head_ref_set": initial_refs,
                "expected_head_set": initial_refs,
            },
        )
        builder.append_fixture(
            "verified-attempt-progressed",
            "attempt_progressed",
            {
                "attempt_id": first_attempt,
                "case_ids": [verified_case],
                "work_state": "implemented",
                "result_ref_set": first_result,
                "evidence_state": "unverified",
                "evidence_digest": first_evidence,
            },
        )

        previous_refs = initial_refs
        for movement in range(1, REAL_SHAPE_PRE_NON_CARRY_MOVES + 1):
            result_refs = generated_ref(movement)
            attempts = [first_attempt] if movement == 1 else []
            sources = (
                [
                    {
                        "attempt_id": first_attempt,
                        "result_ref_set": first_result,
                        "progress_evidence_digest": first_evidence,
                    }
                ]
                if movement == 1
                else []
            )
            record_integration(
                movement,
                operation="merge",
                expected_refs=previous_refs,
                result_refs=result_refs,
                attempt_ids=attempts,
                attempt_sources=sources,
                case_ids=[verified_case] if attempts else [],
            )
            previous_refs = result_refs

        # Verify the first attempt while its original result is still carried.
        # The following non-carry barrier must not retrospectively let this
        # verification justify a later, replaced head.
        pre_barrier_refs = previous_refs
        verification_run, verification_artifact = run_and_artifact(
            "verified-verification",
            run_type="verification",
            artifact_type="verification_report",
            refs=pre_barrier_refs,
            filename="verification-report.md",
        )
        builder.append_fixture(
            "verified-verification-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-real-shape-verified-verification",
                "artifact_id": verification_artifact,
                "run_id": verification_run,
                "case_id": verified_case,
                "status": "not_observed",
                "ref_set": pre_barrier_refs,
            },
        )
        builder.append_fixture(
            "verified-verification-recorded",
            "verification_recorded",
            {
                "verify_artifact_id": verification_artifact,
                "verification_run_id": verification_run,
                "guide_artifact_id": guide_artifact,
                "attempt_ids": [first_attempt],
                "verified_ref_set": pre_barrier_refs,
                "outcome": "passed",
                "emitted_by": "impl-verify",
                "case_results": [{"case_id": verified_case, "result": "resolved"}],
            },
        )
        for number in range(REAL_SHAPE_CARRIED_OBSERVATION_COUNT):
            builder.append_fixture(
                f"pending-pre-barrier-observation-{number:02d}",
                "observation_recorded",
                {
                    "observation_id": f"observation-profile-real-shape-pending-pre-barrier-{number:02d}",
                    "artifact_id": review_artifact,
                    "run_id": review_run,
                    "case_id": pending_case,
                    "status": "persists",
                    "ref_set": initial_refs,
                },
            )

        for movement, operation in enumerate(
            REAL_SHAPE_NON_CARRY_OPERATIONS,
            start=REAL_SHAPE_PRE_NON_CARRY_MOVES + 1,
        ):
            result_refs = generated_ref(movement)
            record_integration(
                movement,
                operation=operation,
                expected_refs=previous_refs,
                result_refs=result_refs,
            )
            previous_refs = result_refs
        post_barrier_refs = previous_refs

        # A source observed after the override remains carryable into the final
        # head.  It is also the normal resolver sample; the original review is
        # retained separately as a deliberate non-carry refusal fixture.
        post_barrier_run, post_barrier_artifact = run_and_artifact(
            "post-barrier-review",
            run_type="review",
            artifact_type="review",
            refs=post_barrier_refs,
            filename="review-two.md",
        )
        post_barrier_case = "case-profile-real-shape-post-barrier"
        builder.append_fixture(
            "post-barrier-case",
            "case_opened",
            {
                "case_id": post_barrier_case,
                "fingerprint": sha256(
                    {"fixture": "real-shape", "case": "post-barrier"}
                ),
                "title": "Profile real-shape post-barrier case",
                "kind": "defect",
                "history_incomplete": False,
            },
        )
        builder.append_fixture(
            "post-barrier-initial-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-real-shape-post-barrier-initial",
                "artifact_id": post_barrier_artifact,
                "run_id": post_barrier_run,
                "case_id": post_barrier_case,
                "status": "open",
                "ref_set": post_barrier_refs,
            },
        )

        for movement in range(
            REAL_SHAPE_PRE_NON_CARRY_MOVES + len(REAL_SHAPE_NON_CARRY_OPERATIONS) + 1,
            REAL_SHAPE_HEAD_MOVEMENT_COUNT,
        ):
            result_refs = generated_ref(movement)
            record_integration(
                movement,
                operation="merge",
                expected_refs=previous_refs,
                result_refs=result_refs,
            )
            previous_refs = result_refs

        second_attempt = "attempt-profile-real-shape-pending"
        second_evidence = sha256({"fixture": "real-shape", "progress": "pending"})
        final_refs = generated_ref(REAL_SHAPE_HEAD_MOVEMENT_COUNT)
        builder.append_fixture(
            "pending-attempt-started",
            "attempt_started",
            {
                "attempt_id": second_attempt,
                "guide_artifact_id": guide_artifact,
                "case_ids": [pending_case],
                "hypothesis_id": "hypothesis-profile-real-shape-pending",
                "hypothesis_digest": sha256(
                    {"fixture": "real-shape", "hypothesis": "pending"}
                ),
                "root_cause_digest": sha256(
                    {"fixture": "real-shape", "root-cause": "pending"}
                ),
                "base_ref_set": previous_refs,
                "head_ref_set": previous_refs,
                "expected_head_set": previous_refs,
            },
        )
        builder.append_fixture(
            "pending-attempt-progressed",
            "attempt_progressed",
            {
                "attempt_id": second_attempt,
                "case_ids": [pending_case],
                "work_state": "implemented",
                "result_ref_set": final_refs,
                "evidence_state": "unverified",
                "evidence_digest": second_evidence,
            },
        )
        record_integration(
            REAL_SHAPE_HEAD_MOVEMENT_COUNT,
            operation="merge",
            expected_refs=previous_refs,
            result_refs=final_refs,
            attempt_ids=[second_attempt],
            attempt_sources=[
                {
                    "attempt_id": second_attempt,
                    "result_ref_set": final_refs,
                    "progress_evidence_digest": second_evidence,
                }
            ],
            case_ids=[pending_case],
        )

        # This verification receipt is intentionally prepared but not recorded.
        # Writer profiling consumes it on a disposable copy and proves the
        # narrow verification-batch path without mutating the template.
        pending_verification_run, pending_verification_artifact = run_and_artifact(
            "pending-verification",
            run_type="verification",
            artifact_type="verification_report",
            refs=final_refs,
            filename="verification-report.md",
        )
        builder.append_fixture(
            "pending-verification-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-real-shape-pending-verification",
                "artifact_id": pending_verification_artifact,
                "run_id": pending_verification_run,
                "case_id": pending_case,
                "status": "persists",
                "ref_set": final_refs,
            },
        )
        builder.append_fixture(
            "post-barrier-carried-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-real-shape-post-barrier-carried",
                "artifact_id": post_barrier_artifact,
                "run_id": post_barrier_run,
                "case_id": post_barrier_case,
                "status": "persists",
                "ref_set": post_barrier_refs,
            },
        )

        filler = 0
        while _event_file_count(root) < REAL_SHAPE_EVENT_COUNT:
            filler += 1
            builder.append_fixture(
                f"filler-run-{filler:03d}",
                "run_recorded",
                {
                    "run_id": f"run-profile-real-shape-filler-{filler:03d}",
                    "run_type": "implementation",
                    "ref_set": final_refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            )
        actual_event_count = _event_file_count(root)
        if actual_event_count != REAL_SHAPE_EVENT_COUNT:
            raise AssertionError(
                "PROFILE_REAL_SHAPE_EVENT_COUNT_MISMATCH:"
                f"expected={REAL_SHAPE_EVENT_COUNT};actual={actual_event_count}"
            )

        graph = load_graph(root)
        if graph.heads != (builder._fixture_head,):
            raise AssertionError("PROFILE_REAL_SHAPE_HEALTHY_HEAD_REQUIRED")
        if len(graph.head_moves) != REAL_SHAPE_HEAD_MOVEMENT_COUNT:
            raise AssertionError(
                "PROFILE_REAL_SHAPE_HEAD_MOVEMENT_MISMATCH:"
                f"expected={REAL_SHAPE_HEAD_MOVEMENT_COUNT};actual={len(graph.head_moves)}"
            )
        pre_barrier_carried = heads_carried_into(
            graph.head_moves[:REAL_SHAPE_PRE_NON_CARRY_MOVES], pre_barrier_refs
        )
        if not any(
            ref_sets_equal(initial_refs, state) for state in pre_barrier_carried
        ):
            raise AssertionError("PROFILE_REAL_SHAPE_PRE_BARRIER_CARRY_MISSING")
        carried = heads_carried_into(graph.head_moves, final_refs)
        if any(ref_sets_equal(initial_refs, state) for state in carried):
            raise AssertionError("PROFILE_REAL_SHAPE_NON_CARRY_REF_LEAK")
        if not any(ref_sets_equal(post_barrier_refs, state) for state in carried):
            raise AssertionError("PROFILE_REAL_SHAPE_POST_BARRIER_CARRY_MISSING")
        if graph.cases[verified_case]["outcome"] != "verified_resolved":
            raise AssertionError("PROFILE_REAL_SHAPE_VERIFICATION_MISSING")
        if graph.attempts[second_attempt]["integration_state"] != "merged":
            raise AssertionError("PROFILE_REAL_SHAPE_PENDING_INTEGRATION_MISSING")

        return {
            "snapshot": builder.snapshot,
            "refs": final_refs,
            "initial_refs": initial_refs,
            "pre_barrier_refs": pre_barrier_refs,
            "post_barrier_refs": post_barrier_refs,
            "source_refs": post_barrier_refs,
            "review_artifacts": [post_barrier_artifact],
            # Resolver/planning samples use the source recorded after the
            # explicit boundary; the pre-boundary source remains only for the
            # refusal assertion below and is never smuggled into a success row.
            "review_cases": [post_barrier_case],
            "primary_artifact": post_barrier_artifact,
            "primary_run": post_barrier_run,
            "non_carry_source_refs": initial_refs,
            "non_carry_source_artifact": review_artifact,
            "non_carry_source_run": review_run,
            "non_carry_source_case": pending_case,
            "case_ids": [pending_case],
            "case_id": pending_case,
            "guide_artifact": guide_artifact,
            "guide_run": guide_run,
            "attempt_id": second_attempt,
            "proof_run": pending_verification_run,
            "proof_artifact": pending_verification_artifact,
            "verification_run": pending_verification_run,
            "verification_artifact": pending_verification_artifact,
            "topology": {
                "event_count": actual_event_count,
                "head_movements": len(graph.head_moves),
                "carry_movements": REAL_SHAPE_HEAD_MOVEMENT_COUNT
                - len(REAL_SHAPE_NON_CARRY_OPERATIONS),
                "non_carry_movements": len(REAL_SHAPE_NON_CARRY_OPERATIONS),
                "non_carry_operations": list(REAL_SHAPE_NON_CARRY_OPERATIONS),
                "carried_ref_observations": REAL_SHAPE_CARRIED_OBSERVATION_COUNT,
                "attempts": len(graph.attempts),
                "integrations": REAL_SHAPE_HEAD_MOVEMENT_COUNT,
                "verification_records": 1,
                "healthy_heads": len(graph.heads),
            },
        }

    def _build_document_heavy(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "document-heavy")
        _, first_artifact, first_case, first_observation = builder.add_review(
            "one", "review-one.md"
        )
        _, second_artifact, second_case, second_observation = builder.add_review(
            "two", "review-two.md"
        )
        return {
            "snapshot": builder.snapshot,
            "refs": builder.refs,
            "review_artifacts": [first_artifact, second_artifact],
            "review_cases": [first_case, second_case],
            "review_observations": [first_observation, second_observation],
            "primary_artifact": first_artifact,
            "primary_run": builder.runs["one"],
        }

    def _build_wide(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "wide")
        builder.add_review("one", "review-one.md")
        labels = ["one"]
        for number in range(1, 9):
            label = f"wide-{number}"
            builder.add_extra_case(label, "one")
            labels.append(label)
        builder.add_guide("guide", labels, ["one"])
        for number, label in enumerate(labels, start=1):
            builder.add_attempt(f"attempt-{number}", "guide", [label])
        companion = ingest_review(
            root,
            snapshot_manifest=builder.snapshot,
            artifact_file=builder.document_path("active-companion.md"),
            project_id=_PROJECT_ID,
            project_key=_PROJECT_KEY,
            repo_id=_PRIMARY_REPO_ID,
            repo_key=_PRIMARY_REPO_KEY,
            review_run_id="run-profile-wide-active-companion",
            artifact_id="artifact-profile-wide-active-companion",
            document_ref=builder.document_ref("active-companion.md"),
            findings=[],
            expected_graph_heads=graph_heads(root),
            recorded_at=builder._timestamp(),
        )
        if companion["status"] != "complete" or not companion["appended"]:
            raise AssertionError(
                f"PROFILE_WIDE_ACTIVE_COMPANION_FAILED:{companion['status']}"
            )
        builder.event_number += 1
        return {
            "snapshot": builder.snapshot,
            "refs": builder.refs,
            "case_ids": [builder.cases[label] for label in labels],
            "guide_artifact": builder.artifacts["guide"],
            "guide_run": builder.runs["guide"],
        }

    def _build_branch_reconcile(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "branch-reconcile")
        builder.add_review("one", "review-one.md")
        parent = graph_heads(root)[0]
        for label in ("branch-a", "branch-b"):
            event = builder.event(
                label,
                "run_recorded",
                {
                    "run_id": f"run-profile-branch-{label}",
                    "run_type": "implementation",
                    "ref_set": builder.refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
            )
            event["parents"] = [parent]
            write_unchecked_event(root, event)
            builder.event_number += 1
        ambiguous_heads = list(graph_heads(root))
        ambiguous_status = lint(root)["status"]
        builder.append(
            "reconcile",
            "reconciliation_recorded",
            {
                "result_ref_set": builder.refs,
                "reason": "Profile fixture reconciles two controlled branches.",
                "mode": "parallel",
                "parallel_head_sets": [builder.refs, builder.refs],
                "case_resolutions": [],
                "attempt_resolutions": [],
            },
        )
        complete_status = lint(root)["status"]
        if ambiguous_status != "ambiguous" or complete_status != "complete":
            raise AssertionError("PROFILE_BRANCH_FIXTURE_STATE_INVALID")
        return {
            "snapshot": builder.snapshot,
            "refs": builder.refs,
            "ambiguous_heads": ambiguous_heads,
            "ambiguous_status": ambiguous_status,
            "complete_status": complete_status,
        }

    def _build_multirepo(self, root: Path) -> dict[str, Any]:
        """Copy the checked-in, presealed two-repository reader fixture.

        The public V4 surface deliberately has no post-genesis writer for a
        second ``repository_registered`` event.  This valid historical shape is
        therefore checked in as immutable event bytes and only copied/read by
        the harness; fixture construction never reaches around that boundary.
        """

        source = _STATIC_FIXTURE_ROOT / "multirepo"
        shutil.copytree(source, root)
        graph = load_graph(root)
        if len(graph.repositories) != 2:
            raise AssertionError("PROFILE_MULTIREPO_FIXTURE_INVALID")
        refs = [
            ref
            for repository in graph.repositories.values()
            for ref in repository["initial_ref_set"]
        ]
        return {
            "refs": refs,
            "repository_count": len(graph.repositories),
            "component_count": len(refs),
        }

    def _build_retry_regression(self, root: Path) -> dict[str, Any]:
        builder = self._base(root, "retry-regression")
        builder.add_review("one", "review-one.md")
        builder.add_guide("guide", ["one"], ["one"])
        builder.add_attempt("blocked", "guide", ["one"], work_state="blocked")
        builder.add_attempt("implemented", "guide", ["one"], work_state="implemented")
        proof_run = "run-profile-retry-regression-proof"
        proof_artifact = "artifact-profile-retry-regression-proof"
        builder.append(
            "proof-run",
            "run_recorded",
            {
                "run_id": proof_run,
                "run_type": "integration",
                "ref_set": builder.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        )
        builder.append(
            "proof-artifact",
            "artifact_registered",
            {
                "artifact_id": proof_artifact,
                "artifact_type": "integration_receipt",
                "document_ref": builder.document_ref("integration-receipt.md"),
                "content_digest": file_digest(
                    builder.document_path("integration-receipt.md")
                ),
                "ref_set": builder.refs,
                "run_id": proof_run,
                "based_on": [],
            },
            artifact_file=builder.document_path("integration-receipt.md"),
        )
        verify_run = "run-profile-retry-regression-verification"
        verify_artifact = "artifact-profile-retry-regression-verification"
        builder.append(
            "verification-run",
            "run_recorded",
            {
                "run_id": verify_run,
                "run_type": "verification",
                "ref_set": builder.refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
        )
        builder.append(
            "verification-artifact",
            "artifact_registered",
            {
                "artifact_id": verify_artifact,
                "artifact_type": "verification_report",
                "document_ref": builder.document_ref("verification-report.md"),
                "content_digest": file_digest(
                    builder.document_path("verification-report.md")
                ),
                "ref_set": builder.refs,
                "run_id": verify_run,
                "based_on": [],
            },
            artifact_file=builder.document_path("verification-report.md"),
        )
        builder.append(
            "verification-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-retry-regression-verification",
                "artifact_id": verify_artifact,
                "run_id": verify_run,
                "case_id": builder.cases["one"],
                "status": "persists",
                "ref_set": builder.refs,
            },
        )
        builder.append(
            "regression-observation",
            "observation_recorded",
            {
                "observation_id": "observation-profile-retry-regression-regression",
                "artifact_id": builder.artifacts["one"],
                "run_id": builder.runs["one"],
                "case_id": builder.cases["one"],
                "status": "regressed",
                "ref_set": builder.refs,
            },
        )
        return {
            "snapshot": builder.snapshot,
            "refs": builder.refs,
            "case_id": builder.cases["one"],
            "guide_artifact": builder.artifacts["guide"],
            "guide_run": builder.runs["guide"],
            "attempt_id": builder.attempts["implemented"],
            "proof_run": proof_run,
            "proof_artifact": proof_artifact,
            "verification_run": verify_run,
            "verification_artifact": verify_artifact,
        }


@dataclass(frozen=True)
class PreparedOperation:
    """One operation with all setup completed outside the timed interval."""

    root: Path
    action: Callable[[], dict[str, Any]]
    template_name: str
    before_manifest: dict[str, Any]
    before_events: int


def _event_file_count(root: Path) -> int:
    directory = root / ".review-lineage" / "v4" / "events"
    return (
        len([path for path in directory.glob("*.json") if path.is_file()])
        if directory.exists()
        else 0
    )


def _as_complete(_: Any = None) -> dict[str, Any]:
    return {"status": "complete"}


class ProfileHarness:
    """Run the derived routine suite only against deterministic disposable roots."""

    def __init__(
        self,
        source_root: Path | str,
        *,
        samples: int = 5,
        warmups: int = 1,
        linear_event_count: int = DEFAULT_LINEAR_EVENT_COUNT,
    ) -> None:
        if samples < 5:
            raise ValueError("PROFILE_REQUIRES_AT_LEAST_FIVE_SAMPLES")
        if warmups < 0:
            raise ValueError("INVALID_PROFILE_WARMUPS")
        if (
            not isinstance(linear_event_count, int)
            or isinstance(linear_event_count, bool)
            or linear_event_count < MIN_LINEAR_EVENT_COUNT
        ):
            raise ValueError(
                f"PROFILE_LINEAR_EVENT_COUNT_MINIMUM:{MIN_LINEAR_EVENT_COUNT}"
            )
        self.source_root = Path(source_root).resolve()
        self.samples = samples
        self.warmups = warmups
        self.linear_event_count = linear_event_count

    @staticmethod
    def _shape_metadata(templates: ProfileTemplates, name: str) -> dict[str, Any]:
        return templates.templates[name].metadata

    @staticmethod
    def _sample_event(
        operation_id: str,
        sample: int,
        event_type: str,
        payload: dict[str, Any],
        refs: list[dict[str, Any]],
    ) -> dict[str, Any]:
        return {
            "event_id": f"evt-profile-sample-{operation_id}-{sample}",
            "event_type": event_type,
            "project": {"project_id": _PROJECT_ID, "project_key": _PROJECT_KEY},
            "scope": [
                {"repo_id": ref["repo_id"], "component": ref["component"]}
                for ref in refs
            ],
            "payload": payload,
        }

    def prepare(
        self, templates: ProfileTemplates, spec: OperationSpec, sample: int
    ) -> PreparedOperation:
        """Construct one invocation and any writer copy before its timer starts."""

        template = templates.templates[spec.scenario]
        root = (
            templates.copy_for_writer(spec.scenario, f"{spec.operation_id}-{sample}")
            if spec.kind == "write"
            else template.root
        )
        metadata = self._shape_metadata(templates, spec.scenario)
        action = self._action(spec, root, metadata, sample)
        return PreparedOperation(
            root=root,
            action=action,
            template_name=spec.scenario,
            before_manifest=_normalised_template_manifest(root),
            before_events=_event_file_count(root),
        )

    def _action(
        self, spec: OperationSpec, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        operation = spec.operation_id
        refs = metadata["refs"]
        if operation in {
            "load-graph",
            "load-graph-branch-reconcile",
            "load-graph-multirepo",
        }:
            return lambda: _as_complete(load_graph(root))
        if operation == "graph-heads":
            return lambda: _as_complete(graph_heads(root))
        if operation == "snapshot-create":
            return lambda: _as_complete(
                create_snapshot(
                    root,
                    repo_id=_PRIMARY_REPO_ID,
                    repo_key=_PRIMARY_REPO_KEY,
                    component=_PRIMARY_COMPONENT,
                )
            )
        if operation == "snapshot-verify":
            return lambda: verify_snapshot(root, metadata["snapshot"])
        if operation == "lint-document-heavy":
            return lambda: lint(root)
        if operation == "project-cases-all":
            return lambda: project_cases(root)
        if operation == "project-cases-one":
            return lambda: project_cases(root, [metadata["case_ids"][0]])
        if operation == "active-planning-set":
            request = self._active_planning_request(root)
            return lambda: project_active_planning_set(root, request)
        if operation.startswith("resolve-"):
            request = self._resolve_request(operation, root, metadata, sample)
            return lambda: resolve(root, request)
        if operation == "verify-artifact":
            return lambda: verify_finalized_artifact(
                root, metadata["primary_artifact"], root / "docs" / "review-one.md"
            )
        if operation == "append":
            expected_heads = graph_heads(root)
            event = self._sample_event(
                operation,
                sample,
                "run_recorded",
                {
                    "run_id": f"run-profile-sample-append-{sample}",
                    "run_type": "implementation",
                    "ref_set": refs,
                    "input_artifact_ids": [],
                    "status": "completed",
                },
                refs,
            )
            return lambda: _as_complete(
                append_lifecycle_event(root, event, expected_heads)
            )
        if operation == "append-conflict":
            return self._append_conflict_action(root, refs, sample)
        if operation == "record-integration":
            return self._integration_action(root, metadata, sample)
        if operation == "register-artifact":
            expected_heads = graph_heads(root)
            event = self._sample_event(
                operation,
                sample,
                "artifact_registered",
                {
                    "artifact_id": f"artifact-profile-sample-register-{sample}",
                    "artifact_type": "review",
                    "document_ref": f"repo:{_PRIMARY_REPO_KEY}@{refs[0]['content_digest']}:docs/register-artifact.md",
                    "content_digest": file_digest(
                        root / "docs" / "register-artifact.md"
                    ),
                    "ref_set": refs,
                    "run_id": metadata["primary_run"],
                    "based_on": [],
                },
                refs,
            )
            return lambda: _as_complete(
                register_finalized_artifact(
                    root, event, expected_heads, root / "docs" / "register-artifact.md"
                )
            )
        if operation == "impl-verify-record":
            return self._verification_action(root, metadata, sample)
        if operation == "impl-verify-batch":
            return self._verification_batch_action(root, metadata, sample)
        if operation.startswith("ingest-"):
            return self._ingress_action(operation, root, metadata, sample)
        raise ValueError(f"UNKNOWN_PROFILE_OPERATION:{operation}")

    @staticmethod
    def _active_planning_request(root: Path) -> dict[str, Any]:
        """Build a full, current verification-handoff request from the wide fixture."""

        graph = load_graph(root)
        ingress = next(
            event
            for _event_id, event in sorted(graph.events.items())
            if event["event_type"] == "review_ingested"
        )
        ingress_artifact = ingress["payload"]["artifact"]
        review_id = ingress_artifact["artifact_id"]
        review = graph.artifacts[review_id]
        current_ref_set = [
            graph.current_refs[key] for key in sorted(graph.current_refs)
        ]
        target = {
            "kind": "local",
            "repo_id": _PRIMARY_REPO_ID,
            "component": _PRIMARY_COMPONENT,
            "measurement": "current",
            "measurement_ref_set": current_ref_set,
        }
        return {
            "schema": ACTIVE_PLANNING_SCHEMA,
            "producer": "redo-code-review",
            "review": {
                "artifact_id": review_id,
                "content_digest": review["content_digest"],
                "run_id": review["run_id"],
                "artifact_type": review["artifact_type"],
                "document_ref": review["document_ref"],
                "ref_set": review["ref_set"],
                "ingress_event_id": ingress["event_id"],
                "ingress_event_digest": ingress["event_digest"],
            },
            "graph_heads": list(graph.heads),
            "current_ref_set": current_ref_set,
            "rows": [
                {
                    "case_id": case_id,
                    "source_observation_id": graph.cases[case_id]["observations"][0],
                    "target": target,
                    "disposition": "verification_handoff",
                    "receipt": {
                        "attempt_id": graph.cases[case_id]["attempts"][0],
                        "missing_evidence": "Profile fixture leaves implemented work unverified.",
                    },
                }
                for case_id, case in sorted(graph.cases.items())
                if case["outcome"] not in INACTIVE_OUTCOMES
            ],
        }

    def _append_conflict_action(
        self, root: Path, refs: list[dict[str, Any]], sample: int
    ) -> Callable[[], dict[str, Any]]:
        expected = graph_heads(root)
        winner = self._sample_event(
            "append-conflict-winner",
            sample,
            "run_recorded",
            {
                "run_id": f"run-profile-sample-conflict-winner-{sample}",
                "run_type": "implementation",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            refs,
        )
        loser = self._sample_event(
            "append-conflict-loser",
            sample,
            "run_recorded",
            {
                "run_id": f"run-profile-sample-conflict-loser-{sample}",
                "run_type": "implementation",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            refs,
        )

        def action() -> dict[str, Any]:
            append_lifecycle_event(root, winner, expected)
            try:
                append_lifecycle_event(root, loser, expected)
            except StaleGraphHead:
                return {"status": "stale", "writer_statuses": ["complete", "stale"]}
            raise AssertionError("PROFILE_CONFLICT_WRITER_DID_NOT_STALE")

        return action

    def _integration_action(
        self, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        refs = metadata["refs"]
        graph = load_graph(root)
        evidence_digest = graph.attempts[metadata["attempt_id"]]["progress_history"][
            -1
        ]["evidence_digest"]
        expected_heads = graph_heads(root)
        event = self._sample_event(
            "record-integration",
            sample,
            "integration_recorded",
            {
                "operation": "merge",
                "expected_head_set": refs,
                "result_ref_set": refs,
                "attempt_ids": [metadata["attempt_id"]],
                "attempt_source_ref_sets": [
                    {
                        "attempt_id": metadata["attempt_id"],
                        "result_ref_set": refs,
                        "progress_evidence_digest": evidence_digest,
                    }
                ],
                "case_ids": [metadata["case_id"]],
                "integration_proof_run_id": metadata["proof_run"],
                "integration_proof_artifact_id": metadata["proof_artifact"],
                "integration_proof_digest": file_digest(
                    root / "docs" / "integration-receipt.md"
                ),
            },
            refs,
        )
        return lambda: _as_complete(
            append_integration_event(
                root, event, expected_heads, root / "docs" / "integration-receipt.md"
            )
        )

    def _verification_action(
        self, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        refs = metadata["refs"]
        expected_heads = graph_heads(root)
        event = self._sample_event(
            "impl-verify-record",
            sample,
            "verification_recorded",
            {
                "verify_artifact_id": metadata["verification_artifact"],
                "verification_run_id": metadata["verification_run"],
                "guide_artifact_id": metadata["guide_artifact"],
                "attempt_ids": [metadata["attempt_id"]],
                "verified_ref_set": refs,
                "outcome": "failed",
                "emitted_by": "impl-verify",
                "case_results": [
                    {"case_id": metadata["case_id"], "result": "unresolved"}
                ],
            },
            refs,
        )
        return lambda: _as_complete(
            append_verification_event(root, event, expected_heads)
        )

    def _verification_batch_action(
        self, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        """Profile the only journaled multi-event writer on an isolated root."""

        refs = metadata["refs"]
        report = root / "docs" / "profile-verification-batch.md"
        report.write_text("# Profile verification batch\n", encoding="utf-8")
        run_id = f"run-profile-verification-batch-{sample}"
        artifact_id = f"artifact-profile-verification-batch-{sample}"
        run = self._sample_event(
            "impl-verify-batch",
            sample,
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "verification",
                "ref_set": refs,
                "input_artifact_ids": [],
                "status": "completed",
            },
            refs,
        )
        artifact = self._sample_event(
            "impl-verify-batch-artifact",
            sample,
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "verification_report",
                "document_ref": f"repo:{_PRIMARY_REPO_KEY}@{refs[0]['content_digest']}:docs/profile-verification-batch.md",
                "content_digest": file_digest(report),
                "ref_set": refs,
                "run_id": run_id,
                "based_on": [],
            },
            refs,
        )
        observation = self._sample_event(
            "impl-verify-batch-observation",
            sample,
            "observation_recorded",
            {
                "observation_id": f"observation-profile-verification-batch-{sample}",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": metadata["case_id"],
                "status": "persists",
                "ref_set": refs,
            },
            refs,
        )
        verification = self._sample_event(
            "impl-verify-batch-closure",
            sample,
            "verification_recorded",
            {
                "verify_artifact_id": artifact_id,
                "verification_run_id": run_id,
                "guide_artifact_id": metadata["guide_artifact"],
                "attempt_ids": [metadata["attempt_id"]],
                "verified_ref_set": refs,
                "outcome": "failed",
                "case_results": [
                    {"case_id": metadata["case_id"], "result": "unresolved"}
                ],
            },
            refs,
        )
        expected_heads = graph_heads(root)
        return lambda: _as_complete(
            append_verification_batch(
                root,
                run_event=run,
                artifact_event=artifact,
                observation_events=[observation],
                verification_event=verification,
                expected_heads=expected_heads,
                artifact_file=report,
            )
        )

    def _resolve_request(
        self, operation: str, root: Path, metadata: dict[str, Any], sample: int
    ) -> dict[str, Any]:
        """Build each resolver-flow request before timing its public API."""

        if operation == "resolve-root-review":
            snapshot = metadata["snapshot"]
            return {
                "flow": "root-review",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "repo_id": _PRIMARY_REPO_ID,
                "repo_key": _PRIMARY_REPO_KEY,
                "source_ref_set": snapshot["ref_set"],
                "review_run_id": f"run-profile-root-review-{sample}",
                "artifact_id": f"artifact-profile-root-review-{sample}",
                "document_ref": f"repo:{_PRIMARY_REPO_KEY}@{snapshot['snapshot_digest']}:docs/ingest-existing.md",
                "expected_graph_heads": ["GENESIS"],
            }
        heads = list(graph_heads(root))
        if operation == "resolve-merge-reviews":
            sources = []
            rows = []
            for number, (artifact_id, case_id, observation_id) in enumerate(
                zip(
                    metadata["review_artifacts"],
                    metadata["review_cases"],
                    metadata["review_observations"],
                    strict=True,
                ),
                start=1,
            ):
                artifact = load_graph(root).artifacts[artifact_id]
                sources.append(
                    {
                        "artifact_id": artifact_id,
                        "artifact_digest": artifact["content_digest"],
                        "source_run_id": artifact["run_id"],
                        "source_ref_set": metadata["refs"],
                        "source_file": str(
                            root
                            / "docs"
                            / f"review-{'one' if number == 1 else 'two'}.md"
                        ),
                    }
                )
                rows.append(
                    {
                        "presentation_key": f"profile-row-{number}",
                        "source_observations": [
                            {
                                "source_artifact_id": artifact_id,
                                "case_id": case_id,
                                "observation_id": observation_id,
                            }
                        ],
                    }
                )
            return {
                "flow": "merge-reviews",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "expected_graph_heads": heads,
                "source_ref_set": metadata["refs"],
                "merge_run_id": f"run-profile-resolve-merge-{sample}",
                "artifact_id": f"artifact-profile-resolve-merge-{sample}",
                "document_ref": f"repo:{_PRIMARY_REPO_KEY}@{metadata['refs'][0]['content_digest']}:docs/merged-review.md",
                "source_artifacts": sources,
                "presentation_rows": rows,
            }
        if operation == "resolve-impl-guide":
            graph = load_graph(root)
            artifact = graph.artifacts[metadata["primary_artifact"]]
            return {
                "flow": "impl-guide",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "expected_graph_heads": heads,
                "case_ids": [metadata["review_cases"][0]],
                "source_artifact_id": metadata["primary_artifact"],
                "source_artifact_digest": artifact["content_digest"],
                "source_run_id": metadata["primary_run"],
                "source_ref_set": metadata.get("source_refs", metadata["refs"]),
            }
        if operation == "resolve-start-impl":
            return {
                "flow": "start-impl",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "expected_graph_heads": heads,
                "guide_artifact_id": metadata["guide_artifact"],
                "guide_artifact_digest": load_graph(root).artifacts[
                    metadata["guide_artifact"]
                ]["content_digest"],
                "guide_run_id": metadata["guide_run"],
                "attempt_id": f"attempt-profile-resolve-start-{sample}",
                "mode": "create",
                "case_ids": [metadata["case_ids"][0]],
                "expected_head_set": metadata["refs"],
            }
        if operation == "resolve-impl-verify":
            return {
                "flow": "impl-verify",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "expected_graph_heads": heads,
                "guide_artifact_id": metadata["guide_artifact"],
                "guide_artifact_digest": load_graph(root).artifacts[
                    metadata["guide_artifact"]
                ]["content_digest"],
                "guide_run_id": metadata["guide_run"],
                "attempt_ids": [metadata["attempt_id"]],
                "case_ids": [metadata["case_id"]],
                "verified_ref_set": metadata["refs"],
                "verification_phase": "prepare",
                "verification_run_id": f"run-profile-resolve-verify-{sample}",
                "verify_artifact_id": f"artifact-profile-resolve-verify-{sample}",
            }
        if operation == "resolve-redo-code-review":
            graph = load_graph(root)
            artifact = graph.artifacts[metadata["primary_artifact"]]
            return {
                "flow": "redo-code-review",
                "project_id": _PROJECT_ID,
                "project_key": _PROJECT_KEY,
                "expected_graph_heads": heads,
                "previous_review_artifact_id": metadata["primary_artifact"],
                "previous_review_artifact_digest": artifact["content_digest"],
                "previous_review_run_id": metadata["primary_run"],
                "audited_ref_set": metadata["refs"],
                "case_ids": [metadata["review_cases"][0]],
            }
        raise ValueError(f"UNKNOWN_RESOLVER_OPERATION:{operation}")

    def _ingress_action(
        self, operation: str, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        refs = metadata["refs"]
        if operation == "ingest-review-fresh":
            snapshot = metadata["snapshot"]
            return lambda: ingest_review(
                root,
                snapshot_manifest=snapshot,
                artifact_file=root / "docs" / "ingest-existing.md",
                project_id=_PROJECT_ID,
                project_key=_PROJECT_KEY,
                repo_id=_PRIMARY_REPO_ID,
                repo_key=_PRIMARY_REPO_KEY,
                review_run_id=f"run-profile-ingest-fresh-{sample}",
                artifact_id=f"artifact-profile-ingest-fresh-{sample}",
                document_ref=f"repo:{_PRIMARY_REPO_KEY}@{snapshot['snapshot_digest']}:docs/ingest-existing.md",
                findings=[self._finding("fresh", sample)],
                expected_graph_heads=["GENESIS"],
            )
        if operation == "ingest-review-existing":
            expected_heads = graph_heads(root)
            return lambda: ingest_review(
                root,
                snapshot_manifest=metadata["snapshot"],
                artifact_file=root / "docs" / "ingest-existing.md",
                project_id=_PROJECT_ID,
                project_key=_PROJECT_KEY,
                repo_id=_PRIMARY_REPO_ID,
                repo_key=_PRIMARY_REPO_KEY,
                review_run_id=f"run-profile-ingest-existing-{sample}",
                artifact_id=f"artifact-profile-ingest-existing-{sample}",
                document_ref=f"repo:{_PRIMARY_REPO_KEY}@{refs[0]['content_digest']}:docs/ingest-existing.md",
                findings=[self._finding("existing", sample)],
                expected_graph_heads=expected_heads,
            )
        if operation == "ingest-proposal":
            expected_heads = graph_heads(root)
            return lambda: ingest_proposal(
                root,
                snapshot_manifest=metadata["snapshot"],
                artifact_file=root / "docs" / "proposal.md",
                project_id=_PROJECT_ID,
                project_key=_PROJECT_KEY,
                repo_id=_PRIMARY_REPO_ID,
                repo_key=_PRIMARY_REPO_KEY,
                proposal_run_id=f"run-profile-proposal-{sample}",
                artifact_id=f"artifact-profile-proposal-{sample}",
                document_ref=f"repo:{_PRIMARY_REPO_KEY}@{refs[0]['content_digest']}:docs/proposal.md",
                items=[self._finding("proposal", sample)],
                expected_graph_heads=expected_heads,
            )
        if operation == "ingest-findings-request":
            expected_heads = graph_heads(root)
            artifact_digest = file_digest(root / "docs" / "review-one.md")
            return lambda: ingest_findings(
                root,
                project_id=_PROJECT_ID,
                project_key=_PROJECT_KEY,
                artifact_id=metadata["primary_artifact"],
                artifact_digest=artifact_digest,
                run_id=metadata["primary_run"],
                findings=[self._finding("findings-request", sample)],
                expected_graph_heads=expected_heads,
            )
        if operation == "ingest-findings-document":
            return self._document_findings_action(root, metadata)
        if operation == "ingest-merged-review":
            return self._merged_review_action(root, metadata, sample)
        raise ValueError(f"UNKNOWN_INGRESS_OPERATION:{operation}")

    @staticmethod
    def _finding(label: str, sample: int) -> dict[str, str]:
        producer = "lineage-profile"
        normalized = {"label": label, "sample": sample}
        return {
            "producer_key": f"PROFILE-{label}-{sample}",
            "fingerprint": review_case_fingerprint(producer, normalized),
            "title": f"Profile fixture finding {label}",
        }

    def _document_findings_action(
        self, root: Path, metadata: dict[str, Any]
    ) -> Callable[[], dict[str, Any]]:
        """Use the production document parser before the normal findings ingress."""

        from .cli import findings_from_registered_document

        artifact_file = root / "docs" / "review-one.md"
        artifact_digest = file_digest(artifact_file)
        expected_heads = graph_heads(root)

        def action() -> dict[str, Any]:
            derived = findings_from_registered_document(
                str(root),
                str(artifact_file),
                artifact_id=metadata["primary_artifact"],
                artifact_digest=artifact_digest,
                producer="lineage-profile-document",
            )
            if derived["status"] != "complete":
                return derived
            return ingest_findings(
                root,
                project_id=_PROJECT_ID,
                project_key=_PROJECT_KEY,
                artifact_id=metadata["primary_artifact"],
                artifact_digest=artifact_digest,
                run_id=metadata["primary_run"],
                findings=derived["findings"],
                expected_graph_heads=expected_heads,
            )

        return action

    def _merged_review_action(
        self, root: Path, metadata: dict[str, Any], sample: int
    ) -> Callable[[], dict[str, Any]]:
        sources = []
        rows = []
        graph = load_graph(root)
        expected_heads = graph_heads(root)
        for number, (artifact_id, case_id, observation_id) in enumerate(
            zip(
                metadata["review_artifacts"],
                metadata["review_cases"],
                metadata["review_observations"],
                strict=True,
            ),
            start=1,
        ):
            artifact = graph.artifacts[artifact_id]
            source_file = root / "docs" / f"review-{'one' if number == 1 else 'two'}.md"
            sources.append(
                {
                    "artifact_id": artifact_id,
                    "artifact_digest": artifact["content_digest"],
                    "source_run_id": artifact["run_id"],
                    "source_ref_set": metadata["refs"],
                    "source_file": str(source_file),
                }
            )
            rows.append(
                {
                    "presentation_key": f"profile-merged-{number}",
                    "source_observations": [
                        {
                            "source_artifact_id": artifact_id,
                            "case_id": case_id,
                            "observation_id": observation_id,
                        }
                    ],
                }
            )
        return lambda: ingest_merged_review(
            root,
            artifact_file=root / "docs" / "merged-review.md",
            project_id=_PROJECT_ID,
            project_key=_PROJECT_KEY,
            merge_run_id=f"run-profile-merged-{sample}",
            artifact_id=f"artifact-profile-merged-{sample}",
            document_ref=f"repo:{_PRIMARY_REPO_KEY}@{metadata['refs'][0]['content_digest']}:docs/merged-review.md",
            source_ref_set=metadata["refs"],
            source_artifacts=sources,
            presentation_rows=rows,
            expected_graph_heads=expected_heads,
        )

    @staticmethod
    def _status(result: Any) -> str:
        if not isinstance(result, dict) or not isinstance(result.get("status"), str):
            raise AssertionError("PROFILE_OPERATION_DID_NOT_RETURN_STATUS")
        return result["status"]

    @staticmethod
    def _counter_rows(
        rows: list[dict[str, int | str]],
    ) -> tuple[list[dict[str, int | str]], list[dict[str, int | str]]]:
        """Keep structural counters separate from timed stage spans.

        ``StageCollector`` intentionally has a very small transport shape.  A
        counter is recognizable without a second collector because it has no
        elapsed time; stage clocks always add both elapsed fields.  The split
        keeps the report useful to a human while leaving absent stages absent.
        """

        stages: list[dict[str, int | str]] = []
        counters: list[dict[str, int | str]] = []
        for row in rows:
            if row["wall_ns"] or row["cpu_ns"]:
                stages.append(row)
            else:
                counters.append(row)
        return stages, counters

    @staticmethod
    def _summary(values: list[int]) -> dict[str, int | float]:
        if not values:
            raise ValueError("PROFILE_SUMMARY_REQUIRES_VALUES")
        ordered = sorted(values)
        p95_index = max(0, math.ceil(len(ordered) * 0.95) - 1)
        return {
            "min_ns": ordered[0],
            "median_ns": statistics.median(ordered),
            "p95_ns": ordered[p95_index],
            "max_ns": ordered[-1],
        }

    def _validate_sample(
        self,
        templates: ProfileTemplates,
        spec: OperationSpec,
        prepared: PreparedOperation,
        result: dict[str, Any],
    ) -> dict[str, Any]:
        """Prove the measured call did not smuggle state across samples."""

        actual_status = self._status(result)
        if actual_status != spec.expected_status:
            raise AssertionError(
                f"PROFILE_STATUS_MISMATCH:{spec.operation_id}:expected={spec.expected_status};actual={actual_status}"
            )
        after_events = _event_file_count(prepared.root)
        event_delta = after_events - prepared.before_events
        if event_delta != spec.event_delta:
            raise AssertionError(
                f"PROFILE_EVENT_DELTA_MISMATCH:{spec.operation_id}:expected={spec.event_delta};actual={event_delta}"
            )
        after_manifest = _normalised_template_manifest(prepared.root)
        if spec.kind == "read" and after_manifest != prepared.before_manifest:
            raise AssertionError(f"PROFILE_READ_MUTATED_ROOT:{spec.operation_id}")
        templates.assert_unchanged(prepared.template_name)
        lint_status: str | None = None
        if spec.kind == "write":
            lint_status = self._status(lint(prepared.root))
            if lint_status != "complete":
                raise AssertionError(
                    f"PROFILE_WRITER_LEFT_INVALID_GRAPH:{spec.operation_id}:{lint_status}"
                )
        return {
            "root_isolation": "disposable-copy"
            if spec.kind == "write"
            else "read-only-template",
            "template_unchanged": True,
            "event_delta": event_delta,
            "lint_status": lint_status,
        }

    def _timed_sample(
        self, templates: ProfileTemplates, spec: OperationSpec, sample: int
    ) -> dict[str, Any]:
        prepared = self.prepare(templates, spec, sample)
        collector = StageCollector()
        with collecting(collector):
            wall_start = time.perf_counter_ns()
            cpu_start = time.process_time_ns()
            result = prepared.action()
            cpu_ns = time.process_time_ns() - cpu_start
            wall_ns = time.perf_counter_ns() - wall_start
        if not isinstance(result, dict):
            raise AssertionError("PROFILE_OPERATION_DID_NOT_RETURN_OBJECT")
        isolation = self._validate_sample(templates, spec, prepared, result)
        stages, counters = self._counter_rows(collector.report())
        observed_stages = {str(row["stage"]) for row in stages}
        missing_stages = sorted(set(spec.stages) - observed_stages)
        if missing_stages:
            raise AssertionError(
                "PROFILE_STAGE_NOT_OBSERVED:"
                + spec.operation_id
                + ":"
                + ",".join(missing_stages)
            )
        return {
            "sample": sample,
            "status": result["status"],
            "wall_ns": wall_ns,
            "cpu_ns": cpu_ns,
            "stages": stages,
            "counters": counters,
            "isolation": isolation,
        }

    @staticmethod
    def _profile_code_row(entry: Any) -> dict[str, Any] | None:
        code = entry.code
        if isinstance(code, str):
            return None
        filename = Path(code.co_filename).resolve()
        package_root = Path(__file__).resolve().parent
        if not filename.is_relative_to(package_root):
            return None
        relative = filename.relative_to(package_root).with_suffix("")
        module = "lineage." + ".".join(relative.parts)
        return {
            "function": f"{module}.{code.co_name}",
            "file": filename.as_posix(),
            "line": code.co_firstlineno,
            "calls": entry.callcount,
            "recursive_calls": entry.reccallcount,
            "internal_ns": int(entry.inlinetime * 1_000_000_000),
            "cumulative_ns": int(entry.totaltime * 1_000_000_000),
        }

    def _function_profile(
        self, templates: ProfileTemplates, spec: OperationSpec, profile_sample: int
    ) -> dict[str, Any]:
        """Profile a fresh invocation separately from all timing samples."""

        prepared = self.prepare(templates, spec, profile_sample)
        profiler = cProfile.Profile()
        result = profiler.runcall(prepared.action)
        if not isinstance(result, dict):
            raise AssertionError("PROFILE_OPERATION_DID_NOT_RETURN_OBJECT")
        isolation = self._validate_sample(templates, spec, prepared, result)
        rows = [
            row
            for entry in profiler.getstats()
            if (row := self._profile_code_row(entry)) is not None
        ]
        rows.sort(key=lambda row: (-int(row["cumulative_ns"]), str(row["function"])))
        return {
            "engine": "cProfile",
            "separate_from_timing_samples": True,
            "status": result["status"],
            "function_rows": rows,
            "isolation": isolation,
        }

    def run(
        self, operations: Iterable[OperationSpec] = ROUTINE_OPERATIONS
    ) -> dict[str, Any]:
        """Run the routine public surface and return machine-readable evidence."""

        selected = tuple(operations)
        if not selected:
            raise ValueError("PROFILE_REQUIRES_OPERATIONS")
        # Validate the whole derived contract first.  ``operations`` is an
        # intentionally useful test/developer slice, not a second suite whose
        # partial command coverage could weaken the dispatcher guard.
        validate_registry()
        known_operations = {row.operation_id for row in ROUTINE_OPERATIONS}
        if len({row.operation_id for row in selected}) != len(selected) or any(
            row.operation_id not in known_operations for row in selected
        ):
            raise ValueError("INVALID_PROFILE_OPERATION_SELECTION")
        census = profile_census(self.source_root)
        operation_reports: list[dict[str, Any]] = []
        with ProfileTemplates(
            linear_event_count=self.linear_event_count,
            required_shapes={spec.scenario for spec in selected},
        ) as templates:
            shape_reports = [
                {
                    "name": template.name,
                    "manifest": template.manifest,
                    "counts": template.counts,
                    "metadata": template.metadata,
                }
                for template in templates.templates.values()
            ]
            for operation_index, spec in enumerate(selected):
                for warmup in range(self.warmups):
                    prepared = self.prepare(
                        templates, spec, -(operation_index * 100 + warmup + 1)
                    )
                    result = prepared.action()
                    if not isinstance(result, dict):
                        raise AssertionError("PROFILE_OPERATION_DID_NOT_RETURN_OBJECT")
                    self._validate_sample(templates, spec, prepared, result)
                samples = [
                    self._timed_sample(templates, spec, sample)
                    for sample in range(self.samples)
                ]
                function_profile = self._function_profile(
                    templates, spec, 1_000_000 + operation_index
                )
                operation_reports.append(
                    {
                        "operation_id": spec.operation_id,
                        "command": spec.command,
                        "kind": spec.kind,
                        "public_api": spec.public_api,
                        "scenario": spec.scenario,
                        "expected_status": spec.expected_status,
                        "expected_event_delta": spec.event_delta,
                        "expected_stages": list(spec.stages),
                        "shape": {
                            "name": templates.templates[spec.scenario].name,
                            "manifest_digest": templates.templates[
                                spec.scenario
                            ].manifest["digest"],
                            "counts": templates.templates[spec.scenario].counts,
                        },
                        "samples": samples,
                        "wall": self._summary([int(row["wall_ns"]) for row in samples]),
                        "cpu": self._summary([int(row["cpu_ns"]) for row in samples]),
                        "function_profile": function_profile,
                    }
                )
                templates.assert_unchanged(spec.scenario)
        report: dict[str, Any] = {
            "schema": PROFILE_SCHEMA,
            "tool": {
                "launcher": "references/lineage-profile.py",
                "source_root": self.source_root.as_posix(),
            },
            "environment": {
                "python": sys.version,
                "implementation": platform.python_implementation(),
                "platform": platform.platform(),
                "architecture": platform.machine(),
                "cpu_model": platform.processor() or "unreported",
                "cpu_count": os.cpu_count(),
                "filesystem_cache": "uncontrolled",
                "process_model": "one steady Python process; writer roots are fresh disposable copies",
            },
            "measurement": {
                "samples_per_operation": self.samples,
                "warmups_per_operation": self.warmups,
                "linear_event_count": self.linear_event_count,
                "timers": ["time.perf_counter_ns", "time.process_time_ns"],
                "function_profiler": "cProfile on one fresh invocation per operation, separate from timing samples",
                "timed_interval": "public API invocation only; fixture construction, writer-copy creation and request construction excluded",
            },
            "census": census,
            "shapes": shape_reports,
            "operations": operation_reports,
            "limitations": [
                "No filesystem-cache flush, CPU pinning, thermal control or cross-host comparison is claimed.",
                "Timing samples are not cProfile samples; cProfile is recorded separately because instrumentation changes timings.",
                "Writer scenarios operate only on copies under a temporary directory and verify both event deltas and immutable templates.",
            ],
        }
        report["profile_digest"] = profile_digest(report)
        validate_profile_report(report)
        return report


def profile_digest(report: Mapping[str, Any]) -> str:
    """Return a stable digest for a complete profile artifact, excluding itself."""

    core = {key: value for key, value in report.items() if key != "profile_digest"}
    return _raw_digest(
        json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )


def _observation_command(value: Any) -> list[str]:
    if (
        not isinstance(value, list)
        or not value
        or len(value) > MAX_OBSERVATION_COMMAND_PARTS
    ):
        raise ValueError("PROFILE_OBSERVATION_COMMAND_REQUIRED")
    command: list[str] = []
    for item in value:
        if (
            not isinstance(item, str)
            or not item
            or len(item.encode("utf-8")) > MAX_OBSERVATION_COMMAND_PART_BYTES
        ):
            raise ValueError("PROFILE_OBSERVATION_COMMAND_INVALID")
        command.append(item)
    return command


def _host_wait_facts(value: Any) -> dict[str, Any]:
    """Normalize host-supplied wait data without inventing local values."""

    fields = ("queue_wait_ns", "dispatch_wait_ns", "queue_depth")
    if value is None:
        return {
            "provided": False,
            "source": "not-supplied",
            **dict.fromkeys(fields),
        }
    if not isinstance(value, Mapping):
        raise ValueError("PROFILE_OBSERVATION_HOST_FACTS_INVALID")
    allowed = {"source", *fields}
    if set(value) - allowed:
        raise ValueError("PROFILE_OBSERVATION_HOST_FACTS_UNKNOWN_FIELD")
    source = value.get("source")
    if not isinstance(source, str) or not source or len(source.encode("utf-8")) > 256:
        raise ValueError("PROFILE_OBSERVATION_HOST_FACTS_SOURCE_REQUIRED")
    normalized: dict[str, Any] = {"provided": True, "source": source}
    for field in fields:
        item = value.get(field)
        if item is not None and (
            not isinstance(item, int) or isinstance(item, bool) or item < 0
        ):
            raise ValueError(f"PROFILE_OBSERVATION_HOST_FACTS_INVALID:{field}")
        normalized[field] = item
    return normalized


def _observation_stage_durations(report: Mapping[str, Any]) -> list[dict[str, Any]]:
    operations = report["operations"]
    if len(operations) > MAX_OBSERVATION_OPERATIONS:
        raise ValueError("PROFILE_OBSERVATION_OPERATION_LIMIT")
    result: list[dict[str, Any]] = []
    for operation in operations:
        operation_id = operation["operation_id"]
        totals: dict[str, dict[str, int]] = {}
        for sample in operation["samples"]:
            for row in sample["stages"]:
                stage = row["stage"]
                if not isinstance(stage, str):
                    raise ValueError("PROFILE_OBSERVATION_STAGE_INVALID")
                total = totals.setdefault(
                    stage, {"calls": 0, "wall_ns": 0, "cpu_ns": 0}
                )
                for key in ("calls", "wall_ns", "cpu_ns"):
                    item = row[key]
                    if not isinstance(item, int) or isinstance(item, bool) or item < 0:
                        raise ValueError("PROFILE_OBSERVATION_STAGE_INVALID")
                    total[key] += item
        if len(totals) > MAX_OBSERVATION_STAGES_PER_OPERATION:
            raise ValueError("PROFILE_OBSERVATION_STAGE_LIMIT")
        result.append(
            {
                "operation_id": operation_id,
                "stages": [
                    {"stage": stage, **totals[stage]} for stage in sorted(totals)
                ],
            }
        )
    return result


def build_profile_observation_receipt(
    report: Mapping[str, Any],
    *,
    command: list[str],
    ref_identity: list[dict[str, Any]],
    host_wait_facts: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a bounded, host-honest receipt from one validated profile report.

    The receipt intentionally carries summaries and stage totals rather than the
    full raw samples or cProfile rows.  It is useful for a before/after
    comparison and small enough to hand to a host without becoming a second
    unbounded profiler artifact.  Queue facts are host-owned: absent data stays
    explicit ``null`` rather than becoming a fabricated zero-duration wait.
    """

    validate_profile_report(report)
    try:
        normalized_refs = validate_ref_set(
            ref_identity, "profile_observation.ref_identity"
        )
    except Exception as exc:  # GraphError is deliberately kept private here.
        raise ValueError("PROFILE_OBSERVATION_REF_IDENTITY_REQUIRED") from exc
    normalized_command = _observation_command(command)
    waits = _host_wait_facts(host_wait_facts)
    environment = report["environment"]
    measurement = report["measurement"]
    core: dict[str, Any] = {
        "schema": PROFILE_OBSERVATION_SCHEMA,
        "command": normalized_command,
        "ref_identity": normalized_refs,
        "toolchain": {
            "launcher": report["tool"]["launcher"],
            "python": environment["python"],
            "implementation": environment["implementation"],
            "platform": environment["platform"],
            "architecture": environment["architecture"],
        },
        "measurement": {
            "samples_per_operation": measurement["samples_per_operation"],
            "warmups_per_operation": measurement["warmups_per_operation"],
            "timers": measurement["timers"],
            "real_shape": next(
                (
                    shape["metadata"].get("topology")
                    for shape in report["shapes"]
                    if shape["name"] == "real-shape"
                ),
                None,
            ),
        },
        "host_wait_facts": waits,
        "stage_durations": _observation_stage_durations(report),
        "profile_digest": report["profile_digest"],
    }
    receipt = {
        **core,
        "observation_digest": _raw_digest(
            json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ),
    }
    encoded = json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True).encode(
        "utf-8"
    )
    if len(encoded) > MAX_OBSERVATION_BYTES:
        raise ValueError("PROFILE_OBSERVATION_TOO_LARGE")
    return receipt


def write_profile_observation(
    path: Path | str,
    receipt: Mapping[str, Any],
    *,
    observed_root: Path | str,
) -> Path:
    """Write a validated observation only outside the checkout it describes."""

    destination = Path(path).expanduser().resolve()
    root = Path(observed_root).resolve()
    try:
        destination.relative_to(root)
    except ValueError:
        pass
    else:
        raise ValueError("PROFILE_OUTPUT_MUST_BE_OUTSIDE_SOURCE_ROOT")
    body = json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if len(body.encode("utf-8")) > MAX_OBSERVATION_BYTES:
        raise ValueError("PROFILE_OBSERVATION_TOO_LARGE")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(body, encoding="utf-8")
    return destination


def validate_profile_report(report: Mapping[str, Any]) -> None:
    """Check report shape and evidence, never assert a performance threshold."""

    if report.get("schema") != PROFILE_SCHEMA:
        raise ValueError("INVALID_PROFILE_SCHEMA")
    measurement = report.get("measurement")
    if (
        not isinstance(measurement, Mapping)
        or int(measurement.get("samples_per_operation", 0)) < 5
    ):
        raise ValueError("PROFILE_REPORT_REQUIRES_FIVE_SAMPLES")
    if int(measurement.get("linear_event_count", 0)) < MIN_LINEAR_EVENT_COUNT:
        raise ValueError("PROFILE_REPORT_LINEAR_EVENT_COUNT_REQUIRED")
    environment = report.get("environment")
    if (
        not isinstance(environment, Mapping)
        or environment.get("filesystem_cache") != "uncontrolled"
    ):
        raise ValueError("PROFILE_REPORT_CACHE_BOUNDARY_REQUIRED")
    operations = report.get("operations")
    if not isinstance(operations, list) or not operations:
        raise ValueError("PROFILE_REPORT_OPERATIONS_REQUIRED")
    known_operations = {item.operation_id for item in ROUTINE_OPERATIONS}
    observed_operation_ids: set[str] = set()
    for operation in operations:
        if not isinstance(operation, Mapping):
            raise ValueError("INVALID_PROFILE_OPERATION")
        operation_id = operation.get("operation_id")
        if not isinstance(operation_id, str) or operation_id not in known_operations:
            raise ValueError("PROFILE_UNKNOWN_OPERATION")
        if operation_id in observed_operation_ids:
            raise ValueError("PROFILE_DUPLICATE_OPERATION")
        observed_operation_ids.add(operation_id)
        samples = operation.get("samples")
        if not isinstance(samples, list) or len(samples) < 5:
            raise ValueError("PROFILE_OPERATION_REQUIRES_FIVE_SAMPLES")
        expected_status = operation.get("expected_status")
        expected_delta = operation.get("expected_event_delta")
        expected_stages = set(operation.get("expected_stages", []))
        for sample in samples:
            if not isinstance(sample, Mapping):
                raise ValueError("INVALID_PROFILE_SAMPLE")
            if (
                sample.get("status") != expected_status
                or sample.get("isolation", {}).get("event_delta") != expected_delta
            ):
                raise ValueError("PROFILE_SAMPLE_CONTRACT_MISMATCH")
            stages = {
                row.get("stage")
                for row in sample.get("stages", [])
                if isinstance(row, Mapping)
            }
            if not expected_stages <= stages:
                raise ValueError("PROFILE_SAMPLE_STAGE_MISMATCH")
        function_profile = operation.get("function_profile")
        if (
            not isinstance(function_profile, Mapping)
            or function_profile.get("engine") != "cProfile"
        ):
            raise ValueError("PROFILE_FUNCTION_PROFILE_REQUIRED")
        if not function_profile.get(
            "separate_from_timing_samples"
        ) or not function_profile.get("function_rows"):
            raise ValueError("PROFILE_FUNCTION_ROWS_REQUIRED")
    if report.get("profile_digest") != profile_digest(report):
        raise ValueError("PROFILE_REPORT_DIGEST_MISMATCH")


__all__ = [
    "COMMAND_CLASSIFICATIONS",
    "DEFAULT_LINEAR_EVENT_COUNT",
    "DOCUMENT_STAGES",
    "INGRESS_STAGES",
    "MAX_OBSERVATION_BYTES",
    "OperationSpec",
    "PROFILE_OBSERVATION_SCHEMA",
    "PROFILE_SCHEMA",
    "READ_STAGES",
    "REAL_SHAPE_EVENT_COUNT",
    "REAL_SHAPE_CARRIED_OBSERVATION_COUNT",
    "REAL_SHAPE_HEAD_MOVEMENT_COUNT",
    "ROUTINE_OPERATIONS",
    "SNAPSHOT_STAGES",
    "WRITER_STAGES",
    "CommandClassification",
    "build_profile_observation_receipt",
    "dispatcher_partition",
    "profile_digest",
    "profile_census",
    "scan_skill_command_sites",
    "validate_profile_report",
    "validate_registry",
    "write_profile_observation",
]
