"""Repository-local, append-only review-lineage V4 primitives."""

from .model import (
    GENESIS,
    PROVENANCE_EVENT_WRITERS,
    Graph,
    GraphError,
    LedgerError,
    StaleGraphHead,
    append_event,
    append_integration_event,
    append_lifecycle_event,
    append_verification_event,
    load_graph,
    recover_initialization,
    register_finalized_artifact,
    verify_finalized_artifact,
    write_atomic_json,
)
from .projection import project_cases
from .resolver import resolve
from .snapshot import SnapshotError, create_snapshot, verify_snapshot
from .ingress import (
    ingest_merged_review,
    ingest_review,
    merge_review_preflight,
    review_case_fingerprint,
    root_review_preflight,
)
from .legacy_bootstrap import (
    LEGACY_PROFILE,
    bootstrap_legacy_ledger,
    inspect_legacy_ledger,
    legacy_bootstrap_preflight,
    legacy_detached_verify_preflight,
    recover_legacy_bootstrap,
    verify_legacy_archive,
)

__all__ = [
    "GENESIS",
    "PROVENANCE_EVENT_WRITERS",
    "Graph",
    "GraphError",
    "LedgerError",
    "StaleGraphHead",
    "append_event",
    "append_integration_event",
    "append_lifecycle_event",
    "append_verification_event",
    "load_graph",
    "project_cases",
    "recover_initialization",
    "register_finalized_artifact",
    "verify_finalized_artifact",
    "write_atomic_json",
    "resolve",
    "SnapshotError",
    "create_snapshot",
    "verify_snapshot",
    "ingest_review",
    "ingest_merged_review",
    "merge_review_preflight",
    "review_case_fingerprint",
    "root_review_preflight",
    "LEGACY_PROFILE",
    "bootstrap_legacy_ledger",
    "inspect_legacy_ledger",
    "legacy_bootstrap_preflight",
    "legacy_detached_verify_preflight",
    "recover_legacy_bootstrap",
    "verify_legacy_archive",
]
