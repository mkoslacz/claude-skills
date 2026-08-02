"""The twenty projection handlers that fold one event into the graph state.

Each ``_apply_*`` method here is reached from exactly one place —
:meth:`lineage.model.Graph.apply` — and mutates the graph state declared on
:class:`lineage.model.Graph`.  They are a mixin rather than free functions
because they must stay bound methods of ``Graph``: the projection's own callers
reach them as ``graph._apply_case_opened(...)``, so turning them into functions
would change a call shape the package's users already depend on.

The dependency runs one way only — ``schema`` -> ``projection_handlers`` ->
``model`` — with no import of ``model`` at all, not even a deferred one.  What
this mixin needs from its host is declared under ``TYPE_CHECKING`` below instead,
so the type checker sees the same state ``Graph`` declares while ``Graph``
remains its one runtime definition.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from .schema import (
    ATTEMPT_WORK_STATES,
    CASE_KINDS,
    CASE_OPENING_ARTIFACT_TYPES,
    EVIDENCE_DIGEST_CONTRACT_V1,
    EVIDENCE_STATES,
    GUIDE_SOURCE_ARTIFACT_TYPES,
    INACTIVE_OUTCOMES,
    OBSERVING_RUN_TYPES,
    VERIFIED_OUTCOME_BY_KIND,
    VERIFIED_OUTCOMES,
    VERIFY_OUTCOMES,
    StaleGraphHead,
    _error,
    attempt_progress_evidence_digest,
    ref_set_matches_current,
    ref_sets_equal,
    ref_snapshot_signature,
    reject_dynamic,
    require_id,
    require_string,
    revision_key,
    revision_signature,
    validate_digest,
    validate_document_ref,
    validate_ref_set,
    validate_root_bootstrap,
)


class ProjectionHandlers:
    """Projection handlers mixed into :class:`lineage.model.Graph`."""

    if TYPE_CHECKING:
        # What this mixin requires of its host.  Declared for the type checker
        # only, so `Graph`'s dataclass fields stay the single runtime
        # definition; mypy checks the two agree.
        events: dict[str, dict[str, Any]]
        active_event_id: str | None
        active_parent_ref_snapshots: tuple[dict[tuple[str, str], dict[str, Any]], ...]
        artifact_edges: dict[str, set[str]]
        artifacts: dict[str, dict[str, Any]]
        attempts: dict[str, dict[str, Any]]
        case_edges: dict[str, set[str]]
        cases: dict[str, dict[str, Any]]
        current_refs: dict[tuple[str, str], dict[str, Any]]
        errors: list[str]
        head_moves: list[dict[str, Any]]
        merge_projections: dict[tuple[str, str], dict[str, Any]]
        observations: dict[str, dict[str, Any]]
        repositories: dict[str, dict[str, Any]]
        review_projections: dict[tuple[str, str], dict[str, Any]]
        root_bootstrap: dict[str, str] | None
        runs: dict[str, dict[str, Any]]
        state_conflict_options: dict[str, set[str]]

        def _artifact(self, artifact_id: Any) -> dict[str, Any]: ...
        def _attempt(self, attempt_id: Any) -> dict[str, Any]: ...
        def _case(self, case_id: Any) -> dict[str, Any]: ...
        def _run(self, run_id: Any) -> dict[str, Any]: ...
        def _require_registered_ref_set(
            self, ref_set: list[dict[str, Any]], label: str
        ) -> None: ...
        def _require_scope_for_ref_set(
            self, ref_set: list[dict[str, Any]], label: str
        ) -> None: ...
        def _validate_single_head_recovery(
            self, payload: dict[str, Any], result: list[dict[str, Any]]
        ) -> None: ...
        def _record_head_move(
            self,
            operation: str,
            previous: list[dict[str, Any]],
            target: list[dict[str, Any]],
        ) -> None: ...
        def heads_carried_into(
            self, verified_ref_set: list[dict[str, Any]]
        ) -> list[list[dict[str, Any]]]: ...
        def ref_set_is_current_or_carried_forward(
            self, ref_set: list[dict[str, Any]]
        ) -> bool: ...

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
        initial_ref_set = validate_ref_set(
            payload.get("initial_ref_set"), "initial_ref_set"
        )
        self._require_scope_for_ref_set(initial_ref_set, "initial_ref_set")
        for ref in initial_ref_set:
            if ref["repo_id"] != repo_id:
                raise _error("REPO_SCOPE_MISMATCH")
            self.current_refs[revision_key(ref)] = ref
        self.repositories[repo_id] = {
            "repo_key": repo_key,
            "initial_ref_set": initial_ref_set,
        }

    def _apply_repository_component(self, payload: dict[str, Any]) -> None:
        repo_id = require_id(payload.get("repo_id"), "repository_component.repo_id")
        repository = self.repositories.get(repo_id)
        if repository is None:
            raise _error(f"MISSING_REF:registered_repo:{repo_id}")
        ref_set = validate_ref_set(
            payload.get("initial_ref_set"), "repository_component.initial_ref_set"
        )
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

    def _apply_artifact(
        self, payload: dict[str, Any], *, allow_merged_review: bool = False
    ) -> None:
        artifact_id = require_id(payload.get("artifact_id"), "artifact_id")
        if artifact_id in self.artifacts:
            raise _error(f"DUPLICATE_ID:artifact:{artifact_id}")
        artifact_type = require_string(payload.get("artifact_type"), "artifact_type")
        if artifact_type not in {
            "review",
            "merged_review",
            "guide",
            "implementation_report",
            "verification_report",
            "release_receipt",
            "legacy",
            "proposal",
        }:
            raise _error("INVALID_ARTIFACT_TYPE")
        if artifact_type == "merged_review" and not allow_merged_review:
            raise _error("MERGED_REVIEW_REQUIRES_INGRESS")
        document_ref = validate_document_ref(
            payload.get("document_ref"), "document_ref"
        )
        content_digest = validate_digest(
            payload.get("content_digest"), "content_digest"
        )
        ref_set = validate_ref_set(payload.get("ref_set"), "artifact.ref_set")
        self._require_registered_ref_set(ref_set, "artifact.ref_set")
        self._require_scope_for_ref_set(ref_set, "artifact.ref_set")
        # ``ref_set`` is the semantic source the run/artifact was produced
        # against.  A document-producing invocation may commit its final bytes
        # afterwards and settle the graph to that commit, so the locator must be
        # allowed to bind to a separately declared immutable document revision.
        # Old events predate the field; their locator remains bound to
        # ``ref_set`` by definition.
        document_ref_set = validate_ref_set(
            payload.get("document_ref_set", ref_set), "artifact.document_ref_set"
        )
        self._require_registered_ref_set(document_ref_set, "artifact.document_ref_set")
        self._require_scope_for_ref_set(document_ref_set, "artifact.document_ref_set")
        run_id = payload.get("run_id")
        run: dict[str, Any] | None = None
        expected_run_types = {
            "review": {"review"},
            "merged_review": {"merge"},
            "guide": {"planning"},
            "implementation_report": {"implementation"},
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
            source_artifact_ids = self._merged_review_source_artifact_ids(
                payload, run=run, based_on_ids=based_on_ids, ref_set=ref_set
            )
        elif artifact_type == "guide":
            guide_case_ids, guide_source_artifact_ids = (
                self._guide_cases_and_source_artifact_ids(
                    payload, run=run, based_on_ids=based_on_ids, ref_set=ref_set
                )
            )
        self.artifact_edges[artifact_id] = set(targets)
        self.artifacts[artifact_id] = {
            "artifact_type": artifact_type,
            "document_ref": document_ref,
            "content_digest": content_digest,
            "ref_set": ref_set,
            "document_ref_set": document_ref_set,
            "based_on": tuple(targets),
            "run_id": run_id,
            "case_ids": guide_case_ids,
            "source_artifact_ids": source_artifact_ids
            if artifact_type == "merged_review"
            else guide_source_artifact_ids,
            "retrieval_handle": payload.get("retrieval_handle"),
        }

    def _merged_review_source_artifact_ids(
        self,
        payload: dict[str, Any],
        *,
        run: dict[str, Any] | None,
        based_on_ids: tuple[str, ...],
        ref_set: list[dict[str, Any]],
    ) -> tuple[str, ...]:
        """Validate what a ``merged_review`` requires beyond a bare artifact.

        Split out of :meth:`_apply_artifact` per artifact type.  It reads and
        raises only; the artifact is written by the caller after every type's
        cascade has passed, so a rejection here still leaves no partial state.
        """

        raw_source_ids = payload.get("source_artifact_ids")
        if not isinstance(raw_source_ids, list) or len(raw_source_ids) < 2:
            raise _error("MISSING_REF:merged_review.source_artifact_ids")
        source_artifact_ids = tuple(
            sorted(
                {
                    require_id(item, "merged_review.source_artifact_ids")
                    for item in raw_source_ids
                }
            )
        )
        if len(source_artifact_ids) != len(raw_source_ids):
            raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")
        if tuple(sorted(based_on_ids)) != source_artifact_ids:
            raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_MISMATCH")
        if (
            run is None
            or tuple(sorted(run["input_artifact_ids"])) != source_artifact_ids
        ):
            raise _error("MERGED_REVIEW_INPUT_MISMATCH")
        for source_artifact_id in source_artifact_ids:
            source_artifact = self._artifact(source_artifact_id)
            if source_artifact["artifact_type"] != "review":
                raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_TYPE_MISMATCH")
            source_run_id = source_artifact.get("run_id")
            if (
                source_run_id is None
                or self._run(source_run_id)["run_type"] != "review"
            ):
                raise _error("MERGED_REVIEW_SOURCE_RUN_TYPE_MISMATCH")
            if not ref_sets_equal(source_artifact["ref_set"], ref_set):
                raise _error("MERGED_REVIEW_SOURCE_REF_MISMATCH")
        return source_artifact_ids

    def _guide_cases_and_source_artifact_ids(
        self,
        payload: dict[str, Any],
        *,
        run: dict[str, Any] | None,
        based_on_ids: tuple[str, ...],
        ref_set: list[dict[str, Any]],
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """Validate what a ``guide`` requires beyond a bare artifact.

        Split out of :meth:`_apply_artifact` per artifact type.  It reads and
        raises only; the artifact is written by the caller after every type's
        cascade has passed, so a rejection here still leaves no partial state.
        """

        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:guide.case_ids")
        guide_case_ids = tuple(
            sorted({require_id(case_id, "guide.case_ids") for case_id in raw_case_ids})
        )
        if len(guide_case_ids) != len(raw_case_ids):
            raise _error("DUPLICATE_CASE_IN_GUIDE")
        for case_id in guide_case_ids:
            case = self._case(case_id)
            if case["outcome"] in INACTIVE_OUTCOMES:
                raise _error(f"CASE_NOT_ACTIVE:{case_id}")
        raw_source_ids = payload.get("source_artifact_ids")
        if not isinstance(raw_source_ids, list) or not raw_source_ids:
            raise _error("MISSING_REF:guide.source_artifact_ids")
        guide_source_artifact_ids = tuple(
            sorted(
                {
                    require_id(item, "guide.source_artifact_ids")
                    for item in raw_source_ids
                }
            )
        )
        if len(guide_source_artifact_ids) != len(raw_source_ids):
            raise _error("DUPLICATE_SOURCE_ARTIFACT_IN_GUIDE")
        if tuple(sorted(based_on_ids)) != guide_source_artifact_ids:
            raise _error("GUIDE_SOURCE_ARTIFACT_MISMATCH")
        if (
            run is None
            or tuple(sorted(run["input_artifact_ids"])) != guide_source_artifact_ids
        ):
            raise _error("GUIDE_PLANNING_INPUT_MISMATCH")
        for source_artifact_id in guide_source_artifact_ids:
            source_artifact = self._artifact(source_artifact_id)
            if source_artifact["artifact_type"] not in GUIDE_SOURCE_ARTIFACT_TYPES:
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
        self._require_guide_case_observations(
            guide_case_ids,
            guide_source_artifact_ids=guide_source_artifact_ids,
            merged_source_artifact_ids=merged_source_artifacts,
            ref_set=ref_set,
        )
        return guide_case_ids, guide_source_artifact_ids

    def _require_guide_case_observations(
        self,
        guide_case_ids: tuple[str, ...],
        *,
        guide_source_artifact_ids: tuple[str, ...],
        merged_source_artifact_ids: list[str],
        ref_set: list[dict[str, Any]],
    ) -> None:
        """Require every planned case to be observed by this guide's own sources.

        A case with ``history_incomplete`` is exempt on both counts, which is
        the only reason a legacy-reconciled case can be planned at all.
        """

        for case_id in guide_case_ids:
            case = self._case(case_id)
            observed = any(
                observation["case_id"] == case_id
                and observation["artifact_id"] in guide_source_artifact_ids
                and self._artifact(observation["artifact_id"])["artifact_type"]
                != "merged_review"
                and ref_sets_equal(observation["ref_set"], ref_set)
                for observation in self.observations.values()
            )
            if not observed and not case["history_incomplete"]:
                raise _error("GUIDE_CASE_SOURCE_OBSERVATION_MISSING")
            for merged_artifact_id in merged_source_artifact_ids:
                projections = [
                    projection
                    for (artifact_id, _), projection in self.merge_projections.items()
                    if artifact_id == merged_artifact_id
                    and case_id in projection["case_ids"]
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

    def _apply_observed_movement(self, movement: Any, source_ref_set: Any) -> None:
        """Replay the legacy observed-movement form without minting new ones.

        Older ledgers contain ``observed`` carries.  They remain immutable and
        replayable, but current ingress never emits the field: a clean checkout
        proves only its present state, not that the active invocation authored
        every intervening change.  New pipeline-owned moves use the dedicated
        settlement writer; every other move reaches the explicit stale/recovery
        boundary instead.
        """

        if movement is None:
            return
        if not isinstance(movement, dict):
            raise _error("INVALID_OBSERVED_MOVEMENT")
        expected = validate_ref_set(
            movement.get("expected_head_set"), "observed_movement.expected_head_set"
        )
        result = validate_ref_set(
            movement.get("result_ref_set"), "observed_movement.result_ref_set"
        )
        # What the movement *claims* is checked before where it points.  These
        # two say the block is not a movement at all; a registration error would
        # otherwise mask them and report the wrong problem.
        if not isinstance(source_ref_set, list) or not ref_sets_equal(
            result, source_ref_set
        ):
            raise _error("OBSERVED_MOVEMENT_MUST_EQUAL_VERIFIED_SOURCE")
        self._require_registered_ref_set(
            expected, "observed_movement.expected_head_set"
        )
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
        self._record_head_move("observed", expected, result)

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
                artifact["artifact_type"] in {"review", "merged_review"}
                for artifact in self.artifacts.values()
            ):
                raise _error("BOOTSTRAP_PROVENANCE_ONLY_ON_ROOT_INGEST")
            self.root_bootstrap = validate_root_bootstrap(
                bootstrap, "review_ingress.bootstrap_provenance"
            )

        run_payload = payload.get("run")
        artifact_payload = payload.get("artifact")
        if not isinstance(run_payload, dict) or not isinstance(artifact_payload, dict):
            raise _error("INVALID_REVIEW_INGRESS")
        self._apply_observed_movement(
            payload.get("observed_movement"), run_payload.get("ref_set")
        )
        self._apply_run(run_payload)
        if artifact_payload.get("run_id") != run_payload.get("run_id"):
            raise _error("REVIEW_INGRESS_ARTIFACT_RUN_MISMATCH")
        self._apply_artifact(artifact_payload)
        artifact_id = require_id(
            artifact_payload.get("artifact_id"), "review_ingress.artifact_id"
        )
        run_id = require_id(run_payload.get("run_id"), "review_ingress.run_id")
        self._apply_case_operations(
            payload.get("case_operations", []), artifact_id=artifact_id, run_id=run_id
        )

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
            producer_key = require_string(
                raw.get("producer_key"), "review_ingress.producer_key"
            )
            if producer_key in seen_keys:
                raise _error("DUPLICATE_REVIEW_PRODUCER_KEY")
            seen_keys.add(producer_key)
            match = require_string(raw.get("match"), "review_ingress.match")
            if match not in {"new", "exact", "related", "regression"}:
                raise _error("INVALID_REVIEW_MATCH")
            case_id = require_id(raw.get("case_id"), "review_ingress.case_id")
            fingerprint = validate_digest(
                raw.get("fingerprint"), "review_ingress.fingerprint"
            )
            if match in {"new", "related"}:
                case_payload = raw.get("case")
                if (
                    not isinstance(case_payload, dict)
                    or case_payload.get("case_id") != case_id
                ):
                    raise _error("REVIEW_INGRESS_CASE_PAYLOAD_MISMATCH")
                if case_payload.get("fingerprint") != fingerprint:
                    raise _error("REVIEW_INGRESS_FINGERPRINT_MISMATCH")
                if any(
                    case["fingerprint"] == fingerprint for case in self.cases.values()
                ):
                    raise _error("CASE_FINGERPRINT_ALREADY_EXISTS")
                self._apply_case_opened(case_payload)
                related_case_ids = raw.get("related_case_ids", [])
                if match == "related":
                    if not isinstance(related_case_ids, list) or not related_case_ids:
                        raise _error("RELATED_CASE_TARGET_REQUIRED")
                    for related_case_id in related_case_ids:
                        if (
                            require_id(
                                related_case_id, "review_ingress.related_case_id"
                            )
                            == case_id
                        ):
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
            if (
                observation.get("artifact_id") != artifact_id
                or observation.get("run_id") != run_id
            ):
                raise _error("REVIEW_INGRESS_OBSERVATION_PROVENANCE_MISMATCH")
            if (
                observation.get("case_id") != case_id
                or observation.get("status") != expected_status
            ):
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

        artifact_id = require_id(
            payload.get("artifact_id"), "findings_observed.artifact_id"
        )
        artifact = self._artifact(artifact_id)
        if artifact["artifact_type"] not in CASE_OPENING_ARTIFACT_TYPES:
            raise _error(f"ARTIFACT_TYPE_CANNOT_OPEN_CASES:{artifact['artifact_type']}")
        run_id = require_id(payload.get("run_id"), "findings_observed.run_id")
        if artifact.get("run_id") != run_id:
            raise _error("FINDINGS_OBSERVED_ARTIFACT_RUN_MISMATCH")
        run = self._run(run_id)
        if run["run_type"] not in OBSERVING_RUN_TYPES:
            raise _error("FINDINGS_OBSERVED_REQUIRES_OBSERVING_RUN")
        digest = validate_digest(
            payload.get("artifact_digest"), "findings_observed.artifact_digest"
        )
        if artifact["content_digest"] != digest:
            raise _error("FINDINGS_OBSERVED_ARTIFACT_DIGEST_MISMATCH")
        ref_set = validate_ref_set(payload.get("ref_set"), "findings_observed.ref_set")
        self._require_registered_ref_set(ref_set, "findings_observed.ref_set")
        self._require_scope_for_ref_set(ref_set, "findings_observed.ref_set")
        if not ref_sets_equal(artifact["ref_set"], ref_set):
            raise _error("FINDINGS_OBSERVED_REF_MISMATCH")
        self._apply_case_operations(
            payload.get("case_operations", []), artifact_id=artifact_id, run_id=run_id
        )

    def _apply_review_merged(self, payload: dict[str, Any]) -> None:
        """Deliberately left whole: materialize one immutable merge presentation without changing cases.

        Validation and projection share a single no-partial-state boundary;
        splitting them would require staging untrusted row state outside the
        graph mutation that consumes it.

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
        merge_ref_set = validate_ref_set(
            run_payload.get("ref_set"), "merged_review.run.ref_set"
        )
        if not ref_set_matches_current(merge_ref_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:merged_review")
        raw_input_ids = run_payload.get("input_artifact_ids")
        if not isinstance(raw_input_ids, list):
            raise _error("MISSING_REF:merged_review.run.input_artifact_ids")
        input_ids = tuple(
            sorted(
                {
                    require_id(item, "merged_review.run.input_artifact_ids")
                    for item in raw_input_ids
                }
            )
        )
        if len(input_ids) != len(raw_input_ids):
            raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")

        receipts: dict[str, dict[str, Any]] = {}
        for raw in raw_receipts:
            if not isinstance(raw, dict):
                raise _error("INVALID_MERGED_REVIEW_SOURCE_RECEIPT")
            source_artifact_id = require_id(
                raw.get("artifact_id"), "merged_review.source_receipt.artifact_id"
            )
            if source_artifact_id in receipts:
                raise _error("DUPLICATE_MERGED_SOURCE_ARTIFACT")
            source_artifact = self._artifact(source_artifact_id)
            if source_artifact["artifact_type"] != "review":
                raise _error("MERGED_REVIEW_SOURCE_ARTIFACT_TYPE_MISMATCH")
            source_digest = validate_digest(
                raw.get("content_digest"), "merged_review.source_receipt.content_digest"
            )
            if source_digest != source_artifact["content_digest"]:
                raise _error("MERGED_REVIEW_SOURCE_DIGEST_MISMATCH")
            source_run_id = require_id(
                raw.get("run_id"), "merged_review.source_receipt.run_id"
            )
            if source_run_id != source_artifact.get("run_id"):
                raise _error("MERGED_REVIEW_SOURCE_RUN_MISMATCH")
            source_run = self._run(source_run_id)
            if source_run["run_type"] != "review":
                raise _error("MERGED_REVIEW_SOURCE_RUN_TYPE_MISMATCH")
            source_ref_set = validate_ref_set(
                raw.get("ref_set"), "merged_review.source_receipt.ref_set"
            )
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
        artifact_id = require_id(
            artifact_payload.get("artifact_id"), "merged_review.artifact_id"
        )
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
                case_id = require_id(
                    raw_observation.get("case_id"),
                    "merged_review.source_observation.case_id",
                )
                observation = self.observations.get(observation_id)
                if observation is None:
                    raise _error(f"MISSING_REF:observation:{observation_id}")
                if (
                    observation["artifact_id"] != source_artifact_id
                    or observation["case_id"] != case_id
                ):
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
                    sorted(
                        source_observations,
                        key=lambda item: (
                            item["source_artifact_id"],
                            item["observation_id"],
                        ),
                    )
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
        target_ids = [
            require_id(target, "case.target_case_ids") for target in raw_targets
        ]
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
        if status in {"open", "persists", "regressed"} and not ref_set_matches_current(
            ref_set, self.current_refs
        ):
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
            carried_forward = self.ref_set_is_current_or_carried_forward(ref_set)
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
        elif status in {"open", "persists"} and case["outcome"] not in {
            "split",
            "merged",
            "duplicate",
        }:
            case["outcome"] = "open"

    def _apply_attempt_started(self, payload: dict[str, Any]) -> None:
        attempt_id = require_id(payload.get("attempt_id"), "attempt_id")
        if attempt_id in self.attempts:
            raise _error(f"DUPLICATE_ID:attempt:{attempt_id}")
        guide_artifact_id = require_id(
            payload.get("guide_artifact_id"), "attempt.guide_artifact_id"
        )
        guide = self._artifact(guide_artifact_id)
        if guide["artifact_type"] != "guide":
            raise _error("ATTEMPT_REQUIRES_GUIDE")
        raw_cases = payload.get("case_ids")
        if not isinstance(raw_cases, list) or not raw_cases:
            raise _error("MISSING_REF:attempt.case_ids")
        case_ids = tuple(
            sorted({require_id(item, "attempt.case_ids") for item in raw_cases})
        )
        if len(case_ids) != len(raw_cases):
            raise _error("DUPLICATE_CASE_IN_ATTEMPT")
        guide_case_ids = tuple(guide["case_ids"] or ())
        if not set(case_ids).issubset(guide_case_ids):
            raise _error("ATTEMPT_GUIDE_CASE_SCOPE_MISMATCH")
        for case_id in case_ids:
            case = self._case(case_id)
            if case["outcome"] in INACTIVE_OUTCOMES:
                raise _error(f"CASE_NOT_ACTIVE:{case_id}")
        hypothesis_id = require_id(
            payload.get("hypothesis_id"), "attempt.hypothesis_id"
        )
        hypothesis_digest = validate_digest(
            payload.get("hypothesis_digest"), "attempt.hypothesis_digest"
        )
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
            payload.get("approach_digest")
            if "approach_digest" in supplied
            else payload.get("root_cause_digest"),
            "attempt.approach_digest"
            if kinds == {"capability"}
            else "attempt.root_cause_digest",
        )
        if "evidence_digest_contract" not in payload:
            evidence_digest_contract = "legacy"
        else:
            raw_evidence_contract = payload["evidence_digest_contract"]
            evidence_digest_contract = require_string(
                raw_evidence_contract, "attempt.evidence_digest_contract"
            )
            if evidence_digest_contract != EVIDENCE_DIGEST_CONTRACT_V1:
                raise _error("INVALID_EVIDENCE_DIGEST_CONTRACT")
        base_ref_set = validate_ref_set(
            payload.get("base_ref_set"), "attempt.base_ref_set"
        )
        head_ref_set = validate_ref_set(
            payload.get("head_ref_set"), "attempt.head_ref_set"
        )
        expected_head_set = validate_ref_set(
            payload.get("expected_head_set"), "attempt.expected_head_set"
        )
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
                    or prior["evidence_state"]
                    in {"failed", "flaky", "environmental", "inconclusive"}
                )
            ):
                raise _error("BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS")
        attempt = {
            "guide_artifact_id": guide_artifact_id,
            "case_ids": case_ids,
            "hypothesis_id": hypothesis_id,
            "hypothesis_digest": hypothesis_digest,
            "root_cause_digest": root_cause_digest,
            "evidence_digest_contract": evidence_digest_contract,
            "base_ref_set": base_ref_set,
            "head_ref_set": head_ref_set,
            "expected_head_set": expected_head_set,
            "result_ref_set": None,
            "integrated_ref_sets": [],
            "integration_records": [],
            "progress_history": [],
            "guide_case_ids": guide_case_ids,
            "outstanding_case_ids": tuple(
                case_id for case_id in guide_case_ids if case_id not in case_ids
            ),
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
        attempt_id = require_id(
            payload.get("attempt_id"), "attempt_progress.attempt_id"
        )
        attempt = self._attempt(attempt_id)
        work_state = require_string(
            payload.get("work_state"), "attempt_progress.work_state"
        )
        if work_state not in ATTEMPT_WORK_STATES - {"planned"}:
            raise _error("INVALID_WORK_STATE")
        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:attempt_progress.case_ids")
        progress_case_ids = tuple(
            sorted(
                {require_id(item, "attempt_progress.case_ids") for item in raw_case_ids}
            )
        )
        if len(progress_case_ids) != len(raw_case_ids):
            raise _error("DUPLICATE_CASE_IN_ATTEMPT_PROGRESS")
        if progress_case_ids != attempt["case_ids"]:
            raise _error("ATTEMPT_PROGRESS_SCOPE_MISMATCH")
        evidence_state = require_string(
            payload.get("evidence_state"), "attempt_progress.evidence_state"
        )
        if evidence_state not in EVIDENCE_STATES:
            raise _error("INVALID_EVIDENCE_STATE")
        if evidence_state == "verified":
            raise _error("ATTEMPT_PROGRESS_CANNOT_VERIFY")
        permitted_evidence = {
            "in_progress": {"unverified"},
            "implemented": {"unverified"},
            "blocked": {
                "unverified",
                "failed",
                "flaky",
                "environmental",
                "inconclusive",
            },
            "abandoned": {
                "unverified",
                "failed",
                "flaky",
                "environmental",
                "inconclusive",
            },
        }
        if evidence_state not in permitted_evidence[work_state]:
            raise _error("ATTEMPT_PROGRESS_EVIDENCE_STATE_MISMATCH")
        evidence_digest = validate_digest(
            payload.get("evidence_digest"), "attempt_progress.evidence_digest"
        )
        evidence: str | None = None
        if attempt["evidence_digest_contract"] == EVIDENCE_DIGEST_CONTRACT_V1:
            evidence = require_string(
                payload.get("evidence"), "attempt_progress.evidence"
            )
            if evidence_digest != attempt_progress_evidence_digest(
                attempt_id, work_state, evidence
            ):
                raise _error("ATTEMPT_PROGRESS_EVIDENCE_DIGEST_MISMATCH")
        allowed_transitions = {
            "planned": {"in_progress", "implemented", "blocked", "abandoned"},
            "in_progress": {"in_progress", "implemented", "blocked", "abandoned"},
            "blocked": {"in_progress", "implemented", "abandoned"},
            "implemented": set(),
            "abandoned": set(),
        }
        if work_state not in allowed_transitions[attempt["work_state"]]:
            raise _error("INVALID_WORK_STATE_TRANSITION")
        normalized_result = validate_ref_set(
            payload.get("result_ref_set"), "attempt_progress.result_ref_set"
        )
        self._require_registered_ref_set(
            normalized_result, "attempt_progress.result_ref_set"
        )
        self._require_scope_for_ref_set(
            normalized_result, "attempt_progress.result_ref_set"
        )
        if {revision_key(ref) for ref in normalized_result} != {
            revision_key(ref) for ref in attempt["expected_head_set"]
        }:
            raise _error("ATTEMPT_RESULT_SCOPE_MISMATCH")
        if work_state == "implemented":
            attempt["result_ref_set"] = normalized_result
        attempt["work_state"] = work_state
        attempt["evidence_state"] = evidence_state
        progress = {
            "event_id": self.active_event_id,
            "case_ids": progress_case_ids,
            "work_state": work_state,
            "result_ref_set": normalized_result,
            "evidence_state": evidence_state,
            "evidence_digest": evidence_digest,
        }
        if evidence is not None:
            progress["evidence"] = evidence
        attempt["progress_history"].append(progress)
        for case_id in attempt["case_ids"]:
            self.cases[case_id]["work_state"] = work_state

    def _apply_integration(self, payload: dict[str, Any]) -> None:
        """Deliberately left whole: validate and apply one atomic integration projection.

        The ref movement, attempts, and affected-case transitions must agree
        before any graph state changes; dividing them would introduce a
        partial-state handoff into the authoritative projection path.
        """

        operation = require_string(payload.get("operation"), "integration.operation")
        valid_operations = {
            "merge",
            "cherry_pick",
            "rebase",
            "manual_hotfix",
            "pipeline_settlement",
            "revert",
            "rollback",
            "override",
        }
        if operation not in valid_operations:
            raise _error("INVALID_INTEGRATION_OPERATION")
        expected = validate_ref_set(
            payload.get("expected_head_set"), "integration.expected_head_set"
        )
        result = validate_ref_set(
            payload.get("result_ref_set"), "integration.result_ref_set"
        )
        self._require_registered_ref_set(expected, "integration.expected_head_set")
        self._require_registered_ref_set(result, "integration.result_ref_set")
        self._require_scope_for_ref_set(result, "integration.result_ref_set")
        if {revision_key(item) for item in expected} != {
            revision_key(item) for item in result
        }:
            raise _error("INTEGRATION_SCOPE_MISMATCH")
        if not ref_set_matches_current(expected, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:integration")
        if operation == "pipeline_settlement":
            self._validate_pipeline_settlement(payload, expected, result)
        # The manifest-era proof triplet (integration run + receipt artifact +
        # receipt digest) died in the lean cutover.  `result_ref_set` is a git
        # commit SHA on a clean tree now, which is itself the revision anyone
        # can check out and verify; a receipt document restating it carried no
        # additional evidence.  Historical events still carrying the proof
        # fields replay unchanged — the fields are simply no longer read.
        attempt_ids = payload.get("attempt_ids", [])
        if not isinstance(attempt_ids, list):
            raise _error("MISSING_REF:integration.attempt_ids")
        normalized_attempt_ids = [
            require_id(item, "integration.attempt_ids") for item in attempt_ids
        ]
        if len(set(normalized_attempt_ids)) != len(normalized_attempt_ids):
            raise _error("DUPLICATE_ATTEMPT_ID")
        attempts = [self._attempt(item) for item in normalized_attempt_ids]
        # This equality carries two rules, and only one of them is the window
        # `## CAS, worktrees, and manual changes` describes. It is also the
        # second of the three rules `start-impl/SKILL.md` composes into "open a
        # round's attempts after the previous round's integration, never
        # before", so relaxing it to `heads_carried_into` — which does reach the
        # abandoned head — repeals that ordering rule silently. The stranding it
        # causes has a sanctioned recovery instead; the contract states it.
        for attempt in attempts:
            if (
                attempt["work_state"] != "implemented"
                or attempt["result_ref_set"] is None
            ):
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
            attempt_id = require_id(
                item.get("attempt_id"), "integration.attempt_source.attempt_id"
            )
            if attempt_id in source_by_attempt:
                raise _error("DUPLICATE_ATTEMPT_ID")
            source_ref_set = validate_ref_set(
                item.get("result_ref_set"), "integration.attempt_source.result_ref_set"
            )
            self._require_registered_ref_set(
                source_ref_set, "integration.attempt_source.result_ref_set"
            )
            evidence_digest = validate_digest(
                item.get("progress_evidence_digest"),
                "integration.attempt_source.progress_evidence_digest",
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
            if (
                latest_progress["work_state"] != "implemented"
                or latest_progress["evidence_digest"] != source_evidence_digest
            ):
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
        normalized_cases = [
            require_id(item, "integration.case_ids") for item in case_ids
        ]
        if len(set(normalized_cases)) != len(normalized_cases):
            raise _error("DUPLICATE_CASE_IN_INTEGRATION")
        for case_id in normalized_cases:
            self._case(case_id)
        attempt_cases = {
            case_id for attempt in attempts for case_id in attempt["case_ids"]
        }
        if attempts and set(normalized_cases) != attempt_cases:
            raise _error("INTEGRATION_CASE_SCOPE_MISMATCH")
        if operation in {
            "manual_hotfix",
            "cherry_pick",
            "rebase",
            "revert",
            "rollback",
            "override",
        }:
            require_string(payload.get("reason"), "integration.reason")
        state = {
            "merge": "merged",
            "cherry_pick": "cherry-picked",
            "rebase": "rebased",
            "manual_hotfix": "manual-hotfix",
            "pipeline_settlement": "settled",
            "revert": "reverted",
            "rollback": "rolled-back",
            "override": "overridden",
        }[operation]
        for ref in result:
            self.current_refs[revision_key(ref)] = ref
        self._record_head_move(operation, expected, result)
        for attempt in attempts:
            attempt["integration_state"] = state
            attempt["integrated_ref_sets"].append(result)
            attempt["integration_records"].append(
                {
                    "event_id": self.active_event_id,
                    "operation": operation,
                    "result_ref_set": result,
                }
            )
        affected_cases = set(normalized_cases)
        for attempt in attempts:
            affected_cases.update(attempt["case_ids"])
        for case_id in affected_cases:
            self.cases[case_id]["integration_state"] = state
            if operation in {"revert", "rollback"}:
                self.cases[case_id]["outcome"] = "reverted"

    def _validate_pipeline_settlement(
        self,
        payload: dict[str, Any],
        expected: list[dict[str, Any]],
        result: list[dict[str, Any]],
    ) -> None:
        """Require the graph-visible half of the dedicated host proof.

        The source checkout proof is intentionally outside the graph and is
        performed by ``lineage.settlement`` immediately before append.  The
        immutable event still carries enough to reject a hand-built lookalike
        on replay: the exact base/result refs, a host-proof digest, and every
        final document digest that the source commit was bound to.
        """

        proof = payload.get("pipeline_settlement")
        if not isinstance(proof, dict) or set(proof) != {
            "invocation_id",
            "intent_digest",
            "expected_ref_set",
            "result_ref_set",
            "document_bindings",
        }:
            raise _error("PIPELINE_SETTLEMENT_PROOF_REQUIRED")
        require_string(proof.get("invocation_id"), "pipeline_settlement.invocation_id")
        validate_digest(proof.get("intent_digest"), "pipeline_settlement.intent_digest")
        proof_expected = validate_ref_set(
            proof.get("expected_ref_set"), "pipeline_settlement.expected_ref_set"
        )
        proof_result = validate_ref_set(
            proof.get("result_ref_set"), "pipeline_settlement.result_ref_set"
        )
        if not ref_sets_equal(proof_expected, expected):
            raise _error("PIPELINE_SETTLEMENT_EXPECTED_REF_MISMATCH")
        if not ref_sets_equal(proof_result, result):
            raise _error("PIPELINE_SETTLEMENT_RESULT_REF_MISMATCH")
        bindings = proof.get("document_bindings")
        if not isinstance(bindings, list) or not bindings:
            raise _error("PIPELINE_SETTLEMENT_DOCUMENT_BINDINGS_REQUIRED")
        paths: set[str] = set()
        for binding in bindings:
            if not isinstance(binding, dict) or set(binding) != {"path", "digest"}:
                raise _error("PIPELINE_SETTLEMENT_DOCUMENT_BINDING_INVALID")
            path = require_string(binding.get("path"), "pipeline_settlement.path")
            if path.startswith("/") or ".." in path.split("/") or "\\" in path:
                raise _error("PIPELINE_SETTLEMENT_DOCUMENT_BINDING_INVALID")
            if path in paths:
                raise _error("PIPELINE_SETTLEMENT_DOCUMENT_BINDING_DUPLICATE")
            paths.add(path)
            validate_digest(binding.get("digest"), "pipeline_settlement.digest")

    def _apply_reconciliation(self, payload: dict[str, Any]) -> None:
        result = validate_ref_set(
            payload.get("result_ref_set"), "reconciliation.result_ref_set"
        )
        self._require_registered_ref_set(result, "reconciliation.result_ref_set")
        self._require_scope_for_ref_set(result, "reconciliation.result_ref_set")
        require_string(payload.get("reason"), "reconciliation.reason")
        mode = payload.get("mode", "parallel")
        if mode == "parallel":
            parallel_ref_sets = payload.get("parallel_head_sets")
            if not isinstance(parallel_ref_sets, list) or len(parallel_ref_sets) < 2:
                raise _error("RECONCILIATION_REQUIRES_PARALLEL_HEADS")
            decoded = [
                validate_ref_set(item, "reconciliation.parallel_head_sets")
                for item in parallel_ref_sets
            ]
            for ref_set in decoded:
                self._require_registered_ref_set(
                    ref_set, "reconciliation.parallel_head_sets"
                )
            declared_keys = set().union(
                *({revision_key(ref) for ref in item} for item in decoded)
            )
            if {revision_key(ref) for ref in result} != declared_keys:
                raise _error("RECONCILIATION_SCOPE_MISMATCH")
            if len(self.active_parent_ref_snapshots) < 2:
                raise _error("RECONCILIATION_REQUIRES_PARALLEL_EVENT_HEADS")
            parent_signatures = {
                ref_snapshot_signature(snapshot)
                for snapshot in self.active_parent_ref_snapshots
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

    def _apply_reconciliation_state_resolutions(self, payload: dict[str, Any]) -> None:
        """Require an explicit choice before a semantic branch conflict clears."""

        raw_case_resolutions = payload.get("case_resolutions", [])
        raw_attempt_resolutions = payload.get("attempt_resolutions", [])
        if not isinstance(raw_case_resolutions, list) or not isinstance(
            raw_attempt_resolutions, list
        ):
            raise _error("INVALID_RECONCILIATION_RESOLUTIONS")
        case_resolutions: dict[str, dict[str, Any]] = {}
        for item in raw_case_resolutions:
            if not isinstance(item, dict):
                raise _error("INVALID_RECONCILIATION_CASE_RESOLUTION")
            case_id = require_id(
                item.get("case_id"), "reconciliation.case_resolution.case_id"
            )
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
            attempt_id = require_id(
                item.get("attempt_id"), "reconciliation.attempt_resolution.attempt_id"
            )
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
                options = self.state_conflict_options.get(
                    f"case:{subject_id}:{field}", set()
                )
                if not isinstance(value, str) or value not in options:
                    unresolved.append(conflict)
                    continue
                self.cases[subject_id][field] = value
                self.state_conflict_options.pop(f"case:{subject_id}:{field}", None)
            elif kind == "PARALLEL_ATTEMPT_STATE_CONFLICT":
                states = attempt_resolutions.get(subject_id, {})
                value = states.get(field)
                options = self.state_conflict_options.get(
                    f"attempt:{subject_id}:{field}", set()
                )
                if not isinstance(value, str) or value not in options:
                    unresolved.append(conflict)
                    continue
                self.attempts[subject_id][field] = value
                self.state_conflict_options.pop(f"attempt:{subject_id}:{field}", None)
            else:
                unresolved.append(conflict)
        self.errors = unresolved

    def _apply_verification(self, payload: dict[str, Any]) -> None:
        verify_artifact_id = require_id(
            payload.get("verify_artifact_id"), "verify_artifact_id"
        )
        verify_artifact = self._artifact(verify_artifact_id)
        if verify_artifact["artifact_type"] != "verification_report":
            raise _error("VERIFY_REQUIRES_VERIFICATION_ARTIFACT")
        if not verify_artifact.get("run_id"):
            raise _error("VERIFY_ARTIFACT_REQUIRES_RUN")
        verification_run_id = require_id(
            payload.get("verification_run_id"), "verification_run_id"
        )
        if verify_artifact["run_id"] != verification_run_id:
            raise _error("VERIFY_ARTIFACT_RUN_MISMATCH")
        verify_run = self._run(verification_run_id)
        if verify_run["run_type"] != "verification":
            raise _error("VERIFY_ARTIFACT_REQUIRES_VERIFICATION_RUN")
        guide_artifact_id = require_id(
            payload.get("guide_artifact_id"), "verify.guide_artifact_id"
        )
        guide = self._artifact(guide_artifact_id)
        if guide["artifact_type"] != "guide":
            raise _error("VERIFY_REQUIRES_GUIDE")
        raw_attempt_ids = payload.get("attempt_ids")
        if not isinstance(raw_attempt_ids, list) or not raw_attempt_ids:
            raise _error("MISSING_REF:verify.attempt_ids")
        normalized_attempt_ids = [
            require_id(item, "verify.attempt_ids") for item in raw_attempt_ids
        ]
        if len(set(normalized_attempt_ids)) != len(normalized_attempt_ids):
            raise _error("DUPLICATE_ATTEMPT_ID")
        attempts = [self._attempt(item) for item in normalized_attempt_ids]
        for attempt in attempts:
            if attempt["guide_artifact_id"] != guide_artifact_id:
                raise _error("VERIFY_GUIDE_ATTEMPT_MISMATCH")
            if attempt["work_state"] != "implemented":
                raise _error("VERIFY_REQUIRES_IMPLEMENTED_ATTEMPT")
        verified_ref_set = validate_ref_set(
            payload.get("verified_ref_set"), "verify.verified_ref_set"
        )
        self._require_registered_ref_set(verified_ref_set, "verify.verified_ref_set")
        self._require_scope_for_ref_set(verified_ref_set, "verify.verified_ref_set")
        if not ref_sets_equal(verify_artifact["ref_set"], verified_ref_set):
            raise _error("VERIFY_ARTIFACT_REF_MISMATCH")
        if not ref_sets_equal(verify_run["ref_set"], verified_ref_set):
            raise _error("VERIFY_RUN_REF_MISMATCH")
        if not ref_set_matches_current(verified_ref_set, self.current_refs):
            raise StaleGraphHead("STALE_CODE_HEAD:verify")
        self._require_attempts_delivered(attempts, verified_ref_set)
        outcome, results, legacy_reconciled = self._verified_case_results(
            payload, attempts
        )
        self._require_verify_observation_coverage(
            results,
            verify_artifact_id=verify_artifact_id,
            verify_run_id=verify_artifact["run_id"],
            verified_ref_set=verified_ref_set,
        )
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

    def _require_attempts_delivered(
        self, attempts: list[dict[str, Any]], verified_ref_set: list[dict[str, Any]]
    ) -> None:
        """Require every verified attempt to have actually delivered this ref set.

        Two shapes qualify and no third: the attempt's own last implemented
        progress landed exactly here, or one of its integration records landed
        on a head carried into here.
        """

        carried_heads = self.heads_carried_into(verified_ref_set)
        for attempt in attempts:
            exact_attempt_ref = attempt["result_ref_set"]
            direct_progress = (
                attempt["progress_history"][-1] if attempt["progress_history"] else None
            )
            exact_candidate = (
                exact_attempt_ref is not None
                and ref_sets_equal(exact_attempt_ref, verified_ref_set)
                and direct_progress is not None
                and direct_progress["work_state"] == "implemented"
                and ref_sets_equal(direct_progress["result_ref_set"], verified_ref_set)
            )
            integrated_candidate = any(
                any(
                    ref_sets_equal(record["result_ref_set"], state)
                    for state in carried_heads
                )
                for record in attempt["integration_records"]
            )
            if not exact_candidate and not integrated_candidate:
                raise _error("VERIFY_REF_ATTEMPT_MISMATCH")

    def _verified_case_results(
        self, payload: dict[str, Any], attempts: list[dict[str, Any]]
    ) -> tuple[str, list[tuple[str, str]], bool]:
        """Validate what a verification claims, and return the claim.

        The run-level ``outcome`` is derived from the per-case results and then
        compared with the one the caller stated, so the two can never disagree
        on the graph.  ``resolved`` additionally requires ``impl-verify`` as the
        emitter — this is where that gate lives.
        """

        outcome = require_string(payload.get("outcome"), "verify.outcome")
        if outcome not in VERIFY_OUTCOMES:
            raise _error("INVALID_VERIFICATION_OUTCOME")
        emitted_by = require_string(payload.get("emitted_by"), "verify.emitted_by")
        raw_results = payload.get("case_results")
        if not isinstance(raw_results, list) or not raw_results:
            raise _error("MISSING_REF:verify.case_results")
        expected_case_ids = {
            case_id for attempt in attempts for case_id in attempt["case_ids"]
        }
        result_ids: set[str] = set()
        results: list[tuple[str, str]] = []
        for item in raw_results:
            if not isinstance(item, dict):
                raise _error("INVALID_VERIFY_CASE_RESULT")
            case_id = require_id(item.get("case_id"), "verify.case_result.case_id")
            self._case(case_id)
            result = require_string(item.get("result"), "verify.case_result.result")
            if result not in {
                "resolved",
                "unresolved",
                "flaky",
                "environmental",
                "inconclusive",
            }:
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
        if (
            any(result == "resolved" for _, result in results)
            and emitted_by != "impl-verify"
        ):
            raise _error("VERIFIED_RESOLVED_REQUIRES_IMPL_VERIFY")
        legacy_reconciled = payload.get("legacy_reconciled", False)
        if not isinstance(legacy_reconciled, bool):
            raise _error("INVALID_LEGACY_RECONCILED")
        return outcome, results, legacy_reconciled

    def _require_verify_observation_coverage(
        self,
        results: list[tuple[str, str]],
        *,
        verify_artifact_id: str,
        verify_run_id: Any,
        verified_ref_set: list[dict[str, Any]],
    ) -> None:
        """Require each claimed case result to rest on exactly one observation.

        The verification report has to have *looked* at each case at this ref
        set, and the observation it recorded has to say the same thing the case
        result says — otherwise a claim could close a case the report never saw.
        """

        observation_statuses = {
            case_id: [
                observation["status"]
                for observation in self.observations.values()
                if observation["artifact_id"] == verify_artifact_id
                and observation["run_id"] == verify_run_id
                and observation["case_id"] == case_id
                and ref_sets_equal(observation["ref_set"], verified_ref_set)
            ]
            for case_id, _ in results
        }
        for case_id, result in results:
            expected_observation = {
                "resolved": "not_observed",
                "unresolved": "persists",
            }.get(result, result)
            if observation_statuses[case_id] != [expected_observation]:
                raise _error("VERIFY_OBSERVATION_COVERAGE_MISMATCH")

    def _apply_case_outcome(self, payload: dict[str, Any]) -> None:
        outcome = require_string(payload.get("outcome"), "case_outcome.outcome")
        if outcome not in {"accepted-risk", "deferred"}:
            raise _error("INVALID_CASE_OUTCOME")
        raw_case_ids = payload.get("case_ids")
        if not isinstance(raw_case_ids, list) or not raw_case_ids:
            raise _error("MISSING_REF:case_outcome.case_ids")
        if outcome in {"accepted-risk", "deferred"}:
            require_string(payload.get("reason"), "case_outcome.reason")
            review_after = require_string(
                payload.get("review_after"), "case_outcome.review_after"
            )
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", review_after):
                raise _error("INVALID_REVIEW_AFTER")
        for item in raw_case_ids:
            case = self._case(item)
            case["outcome"] = outcome

    def _apply_release(self, payload: dict[str, Any]) -> None:
        release_state = require_string(
            payload.get("release_state"), "release.release_state"
        )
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
