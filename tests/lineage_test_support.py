"""Small, dependency-free builders for V4 lineage test vectors.

The production ledger stores sealed content-addressed JSON events.  Test
fixtures describe semantic scenarios instead of checked-in digest files, so the
helpers materialise each vector inside a temporary repository and still drive
the public append/load/resolve APIs.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from lineage.model import (
    append_event,
    append_verification_event,
    init_ledger,
    load_graph,
    sha256,
    write_unchecked_event,
)


FIXTURES = Path(__file__).parent / "fixtures" / "v4"


def fixture(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _hex(seed: str, length: int = 64) -> str:
    value = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    if length <= len(value):
        return value[:length]
    return (value * ((length // len(value)) + 1))[:length]


def digest(seed: str) -> str:
    return "sha256:" + _hex(seed)


def git_ref(seed: str) -> str:
    return "git:" + _hex(seed, 40)


def tree_ref(seed: str) -> str:
    return "git-tree:" + _hex(seed, 40)


def ref_set(repo_id: str, component: str, seed: str) -> list[dict[str, str]]:
    return [
        {
            "repo_id": repo_id,
            "component": component,
            "head": git_ref(f"{seed}:head"),
            "tree": tree_ref(f"{seed}:tree"),
            "content_digest": digest(f"{seed}:content"),
        }
    ]


def combine_ref_sets(*sets: list[dict[str, str]]) -> list[dict[str, str]]:
    return [item for ref_set_item in sets for item in ref_set_item]


class LedgerHarness:
    """A temporary V4 project with terse event constructors for tests."""

    project = {
        "project_id": "project-v4",
        "project_key": "acme/review-lineage",
        "initiative_id": "initiative-v4",
    }
    primary_repo_id = "repo-web"
    primary_component = "web"

    def __init__(self) -> None:
        self._temporary = tempfile.TemporaryDirectory(prefix="lineage-v4-test-")
        self.root = Path(self._temporary.name)
        self.base_refs = ref_set(
            self.primary_repo_id, self.primary_component, "base-web"
        )
        self.project_event, self.repository_event = init_ledger(
            self.root,
            project_id=self.project["project_id"],
            project_key=self.project["project_key"],
            initiative_id=self.project["initiative_id"],
            repo_id=self.primary_repo_id,
            repo_key="github.com/acme/web",
            initial_ref_set=self.base_refs,
        )

    def close(self) -> None:
        self._temporary.cleanup()

    @property
    def graph(self):
        return load_graph(self.root)

    @property
    def heads(self) -> tuple[str, ...]:
        return self.graph.heads

    @staticmethod
    def scope(refs: list[dict[str, str]]) -> list[dict[str, str]]:
        return [
            {"repo_id": item["repo_id"], "component": item["component"]}
            for item in refs
        ]

    def raw_event(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return {
            "event_id": event_id,
            "event_type": event_type,
            "project": self.project,
            "scope": scope if scope is not None else [],
            "payload": payload,
        }

    def append(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        expected_heads: Iterable[str] | str | None = None,
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        return append_event(
            self.root,
            self.raw_event(event_id, event_type, payload, scope=scope),
            self.heads if expected_heads is None else expected_heads,
        )

    def unchecked(
        self,
        event_id: str,
        event_type: str,
        payload: dict[str, Any],
        *,
        parents: Iterable[str],
        scope: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        raw = self.raw_event(event_id, event_type, payload, scope=scope)
        raw["parents"] = list(parents)
        return write_unchecked_event(self.root, raw)

    def register_repository(
        self, repo_id: str, repo_key: str, refs: list[dict[str, str]]
    ) -> dict[str, Any]:
        return self.append(
            f"evt-repo-{repo_id}",
            "repository_registered",
            {"repo_id": repo_id, "repo_key": repo_key, "initial_ref_set": refs},
            scope=self.scope(refs),
        )

    def open_case(
        self,
        case_id: str,
        *,
        title: str | None = None,
        history_incomplete: bool = False,
        legacy_root: str | None = None,
        kind: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "case_id": case_id,
            "fingerprint": digest(f"fingerprint:{case_id}"),
            "title": title or case_id,
            "history_incomplete": history_incomplete,
        }
        if kind is not None:
            payload["kind"] = kind
        if legacy_root is not None:
            payload["legacy_root"] = legacy_root
        return self.append(f"evt-case-{case_id}", "case_opened", payload)

    def run_and_artifact(
        self,
        prefix: str,
        *,
        run_type: str,
        artifact_type: str,
        refs: list[dict[str, str]],
        input_artifact_ids: list[str] | None = None,
    ) -> tuple[str, str]:
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        self.append(
            f"evt-run-{prefix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": run_type,
                "ref_set": refs,
                "input_artifact_ids": input_artifact_ids or [],
                "status": "completed",
            },
            scope=self.scope(refs),
        )
        self.append(
            f"evt-artifact-{prefix}",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": artifact_type,
                "document_ref": f"repo:acme/review-lineage@{git_ref('document:' + prefix)}:docs/{prefix}.md",
                "content_digest": digest(f"artifact:{prefix}"),
                "ref_set": refs,
                "run_id": run_id,
                "based_on": input_artifact_ids or [],
            },
            scope=self.scope(refs),
        )
        return run_id, artifact_id

    def observe(
        self, prefix: str, case_id: str, refs: list[dict[str, str]], status: str
    ) -> tuple[str, str]:
        run_id, artifact_id = self.run_and_artifact(
            prefix, run_type="review", artifact_type="review", refs=refs
        )
        self.append(
            f"evt-observation-{prefix}",
            "observation_recorded",
            {
                "observation_id": f"observation-{prefix}",
                "artifact_id": artifact_id,
                "run_id": run_id,
                "case_id": case_id,
                "status": status,
                "ref_set": refs,
            },
            scope=self.scope(refs),
        )
        return run_id, artifact_id

    def guide(
        self,
        prefix: str,
        refs: list[dict[str, str]],
        *,
        inputs: list[str] | None = None,
        case_ids: list[str] | None = None,
        content_digest: str | None = None,
        document_ref: str | None = None,
    ) -> str:
        source_ids = inputs
        if source_ids is None:
            source_run_id, source_id = self.run_and_artifact(
                f"{prefix}-source", run_type="review", artifact_type="review", refs=refs
            )
            source_ids = [source_id]
            for index, case_id in enumerate(
                case_ids if case_ids is not None else sorted(self.graph.cases), start=1
            ):
                self.append(
                    f"evt-observation-{prefix}-source-{index}",
                    "observation_recorded",
                    {
                        "observation_id": f"observation-{prefix}-source-{index}",
                        "artifact_id": source_id,
                        "run_id": source_run_id,
                        "case_id": case_id,
                        "status": "open",
                        "ref_set": refs,
                    },
                    scope=self.scope(refs),
                )
        run_id = f"run-{prefix}"
        artifact_id = f"artifact-{prefix}"
        self.append(
            f"evt-run-{prefix}",
            "run_recorded",
            {
                "run_id": run_id,
                "run_type": "planning",
                "ref_set": refs,
                "input_artifact_ids": source_ids,
                "status": "completed",
            },
            scope=self.scope(refs),
        )
        self.append(
            f"evt-artifact-{prefix}",
            "artifact_registered",
            {
                "artifact_id": artifact_id,
                "artifact_type": "guide",
                "document_ref": document_ref
                or f"repo:acme/review-lineage@{git_ref('document:' + prefix)}:docs/{prefix}.md",
                "content_digest": content_digest or digest(f"artifact:{prefix}"),
                "ref_set": refs,
                "run_id": run_id,
                "based_on": source_ids,
                "source_artifact_ids": source_ids,
                "case_ids": sorted(
                    case_ids if case_ids is not None else self.graph.cases
                ),
            },
            scope=self.scope(refs),
        )
        return artifact_id

    def start_attempt(
        self,
        attempt_id: str,
        guide_artifact_id: str,
        case_ids: list[str],
        refs: list[dict[str, str]],
        *,
        hypothesis: str = "hypothesis-one",
        root_cause: str = "root-cause-one",
        approach: str | None = None,
    ) -> dict[str, Any]:
        # A capability attempt names its approach; only a defect attempt has a
        # root cause to name.
        strategy = (
            {"approach_digest": sha256({"approach": approach})}
            if approach is not None
            else {"root_cause_digest": digest(root_cause)}
        )
        return self.append(
            f"evt-attempt-{attempt_id}",
            "attempt_started",
            {
                "attempt_id": attempt_id,
                "guide_artifact_id": guide_artifact_id,
                "case_ids": case_ids,
                "hypothesis_id": hypothesis,
                "hypothesis_digest": digest(hypothesis),
                **strategy,
                "base_ref_set": refs,
                "head_ref_set": refs,
                "expected_head_set": refs,
            },
            scope=self.scope(refs),
        )

    def progress_attempt(
        self, attempt_id: str, result_refs: list[dict[str, str]]
    ) -> dict[str, Any]:
        attempt = self.graph.attempts[attempt_id]
        return self.append(
            f"evt-progress-{attempt_id}",
            "attempt_progressed",
            {
                "attempt_id": attempt_id,
                "case_ids": list(attempt["case_ids"]),
                "work_state": "implemented",
                "result_ref_set": result_refs,
                "evidence_state": "unverified",
                "evidence_digest": digest(f"attempt-progress:{attempt_id}"),
            },
            scope=self.scope(result_refs),
        )

    def integrate(
        self,
        prefix: str,
        *,
        operation: str,
        expected_refs: list[dict[str, str]],
        result_refs: list[dict[str, str]],
        attempt_ids: list[str] | None = None,
        case_ids: list[str] | None = None,
        reason: str | None = None,
    ) -> dict[str, Any]:
        graph = self.graph
        selected_case_ids = case_ids
        if selected_case_ids is None and attempt_ids:
            selected_case_ids = sorted(
                {
                    case_id
                    for attempt_id in attempt_ids
                    for case_id in graph.attempts[attempt_id]["case_ids"]
                }
            )
        proof_run_id, proof_artifact_id = self.run_and_artifact(
            f"integration-proof-{prefix}",
            run_type="integration",
            artifact_type="integration_receipt",
            refs=result_refs,
        )
        proof_artifact = self.graph.artifacts[proof_artifact_id]
        payload: dict[str, Any] = {
            "operation": operation,
            "expected_head_set": expected_refs,
            "result_ref_set": result_refs,
            "attempt_ids": attempt_ids or [],
            "case_ids": selected_case_ids or [],
            "integration_proof_run_id": proof_run_id,
            "integration_proof_artifact_id": proof_artifact_id,
            "integration_proof_digest": proof_artifact["content_digest"],
        }
        if attempt_ids:
            graph = self.graph
            payload["attempt_source_ref_sets"] = [
                {
                    "attempt_id": attempt_id,
                    "result_ref_set": graph.attempts[attempt_id]["result_ref_set"],
                    "progress_evidence_digest": graph.attempts[attempt_id][
                        "progress_history"
                    ][-1]["evidence_digest"],
                }
                for attempt_id in attempt_ids
            ]
        else:
            payload["attempt_source_ref_sets"] = []
        if reason is not None:
            payload["reason"] = reason
        return self.append(
            f"evt-integration-{prefix}",
            "integration_recorded",
            payload,
            scope=self.scope(result_refs),
        )

    def verify(
        self,
        prefix: str,
        *,
        guide_artifact_id: str,
        attempt_ids: list[str],
        refs: list[dict[str, str]],
        outcome: str,
        case_results: list[dict[str, str]],
        legacy_reconciled: bool = False,
        emitted_by: str = "impl-verify",
    ) -> tuple[str, str]:
        run_id, artifact_id = self.run_and_artifact(
            prefix,
            run_type="verification",
            artifact_type="verification_report",
            refs=refs,
        )
        payload: dict[str, Any] = {
            "verify_artifact_id": artifact_id,
            "verification_run_id": run_id,
            "guide_artifact_id": guide_artifact_id,
            "attempt_ids": attempt_ids,
            "verified_ref_set": refs,
            "outcome": outcome,
            "emitted_by": emitted_by,
            "case_results": case_results,
        }
        if legacy_reconciled:
            payload["legacy_reconciled"] = True
        observation_status = {
            "resolved": "not_observed",
            "unresolved": "persists",
        }
        for index, case_result in enumerate(case_results, start=1):
            case_id = case_result["case_id"]
            self.append(
                f"evt-observation-{prefix}-{index}",
                "observation_recorded",
                {
                    "observation_id": f"observation-{prefix}-{index}",
                    "artifact_id": artifact_id,
                    "run_id": run_id,
                    "case_id": case_id,
                    "status": observation_status.get(
                        case_result["result"], case_result["result"]
                    ),
                    "ref_set": refs,
                },
                scope=self.scope(refs),
            )
        append_verification_event(
            self.root,
            self.raw_event(
                f"evt-verification-{prefix}",
                "verification_recorded",
                payload,
                scope=self.scope(refs),
            ),
            self.heads,
        )
        return run_id, artifact_id

    def request(self, flow: str, case_ids: list[str], **extra: Any) -> dict[str, Any]:
        # Resolver requests in the fixtures deliberately use the same public
        # immutable identities as skills do. Populate known artifact/run pairs
        # so individual scenarios can stay focused on the invariant under test.
        graph = self.graph
        identity_fields = {
            "source_artifact_id": ("source_artifact_digest", "source_run_id"),
            "guide_artifact_id": ("guide_artifact_digest", "guide_run_id"),
            "previous_review_artifact_id": (
                "previous_review_artifact_digest",
                "previous_review_run_id",
            ),
        }
        for artifact_field, (digest_field, run_field) in identity_fields.items():
            artifact_id = extra.get(artifact_field)
            artifact = graph.artifacts.get(artifact_id)
            if artifact is not None:
                extra.setdefault(digest_field, artifact["content_digest"])
                extra.setdefault(run_field, artifact["run_id"])
        if flow == "impl-verify":
            extra.setdefault("verification_phase", "prepare")
            extra.setdefault("verification_run_id", "run-preflight-verify")
            extra.setdefault("verify_artifact_id", "artifact-preflight-verify")
        return {
            "flow": flow,
            "project_id": self.project["project_id"],
            "project_key": self.project["project_key"],
            "expected_graph_heads": list(self.heads),
            "case_ids": case_ids,
            **extra,
        }
