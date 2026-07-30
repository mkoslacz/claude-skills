"""Repository-local, append-only review-lineage V4 primitives.

The package exports one general lifecycle writer plus named dedicated writers
for provenance-establishing events.  ``append_event``, the layer below them,
is package-internal and deliberately absent from ``__all__`` — exporting it
beside the guarded writers would let a caller bypass their authority checks.
"""

from .model import (
    GENESIS,
    PROVENANCE_EVENT_WRITERS,
    Graph,
    GraphError,
    LedgerError,
    StaleGraphHead,
    append_guide_bound_attempt,
    append_integration_event,
    append_lifecycle_event,
    append_verification_batch,
    append_verification_event,
    load_graph,
    recover_initialization,
    recover_verification_batch,
    register_finalized_artifact,
    verify_finalized_artifact,
    verification_batch_transaction_path,
    write_atomic_json,
)
from .projection import project_cases
from .active_planning import project_active_planning_set
from .resolver import resolve
from .snapshot import SnapshotError, create_snapshot, verify_snapshot
from .ingress import (
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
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
    "append_guide_bound_attempt",
    "append_integration_event",
    "append_lifecycle_event",
    "append_verification_batch",
    "append_verification_event",
    "load_graph",
    "project_cases",
    "project_active_planning_set",
    "recover_initialization",
    "recover_verification_batch",
    "register_finalized_artifact",
    "verify_finalized_artifact",
    "verification_batch_transaction_path",
    "write_atomic_json",
    "resolve",
    "SnapshotError",
    "create_snapshot",
    "verify_snapshot",
    "ingest_review",
    "ingest_findings",
    "ingest_merged_review",
    "ingest_proposal",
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
