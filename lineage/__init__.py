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
    append_lifecycle_event,
    append_verification_batch,
    finalize_pipeline_artifact,
    finalize_pipeline_verification_batch,
    load_graph,
    prepare_pipeline_settlement,
    recover_initialization,
    recover_verification_batch,
    register_finalized_artifact,
    verify_finalized_artifact,
    verification_batch_transaction_path,
    write_atomic_json,
)
from .projection import project_cases
from .active_planning import project_active_planning_set
from .digests import DigestError, file_digest
from .git_head import GitHeadError, current_git_ref_set, require_ref_set_matches_git
from .ingress import (
    ingest_findings,
    ingest_merged_review,
    ingest_proposal,
    ingest_review,
    merge_review_preflight,
    review_case_fingerprint,
    root_review_preflight,
)

__all__ = [
    "GENESIS",
    "PROVENANCE_EVENT_WRITERS",
    "Graph",
    "GraphError",
    "LedgerError",
    "StaleGraphHead",
    "append_lifecycle_event",
    "append_verification_batch",
    "finalize_pipeline_artifact",
    "finalize_pipeline_verification_batch",
    "load_graph",
    "prepare_pipeline_settlement",
    "project_cases",
    "project_active_planning_set",
    "recover_initialization",
    "recover_verification_batch",
    "register_finalized_artifact",
    "verify_finalized_artifact",
    "verification_batch_transaction_path",
    "write_atomic_json",
    "DigestError",
    "file_digest",
    "GitHeadError",
    "current_git_ref_set",
    "require_ref_set_matches_git",
    "ingest_review",
    "ingest_findings",
    "ingest_merged_review",
    "ingest_proposal",
    "merge_review_preflight",
    "review_case_fingerprint",
    "root_review_preflight",
]
