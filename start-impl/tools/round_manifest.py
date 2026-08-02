#!/usr/bin/env python3
"""Compile a repository-only workstream DAG and ready layer."""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path


TOOLS_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = TOOLS_ROOT.parents[1]
for import_root in (REPOSITORY_ROOT, TOOLS_ROOT):
    if str(import_root) not in sys.path:
        sys.path.insert(0, str(import_root))

from lineage.artifact_binding import (  # noqa: E402
    artifact_binding_projection,
    read_bound_document_bytes,
)
from lineage.digests import sha256_bytes  # noqa: E402
from lineage.locator import parse_document_ref  # noqa: E402
from lineage.model import GraphError, LedgerError, load_graph  # noqa: E402

from execution_contract import (  # noqa: E402
    ContractError,
    compile_round_manifest,
    load_json,
    prepare_external_output,
    write_prepared_json,
)


def source_bound_guide_request(
    root: Path, request: object
) -> tuple[object, bytes | None]:
    """Resolve a registered guide to its effective immutable document binding.

    This adapter is intentionally the only graph-aware part of the manifest
    compiler.  A request names an artifact ID and digest, never a file path or
    Git revision.  The graph resolves the effective binding; the binding reader
    then reads the exact Git blob and refuses a missing repository, a missing
    bound revision, or any digest mismatch.  The pure contract receives the
    resulting bytes plus a compact ``git:<sha>:<path>`` proof only.
    """

    if not isinstance(request, dict) or "guide" not in request:
        return request, None
    guide = request["guide"]
    if not isinstance(guide, dict) or set(guide) != {"artifact_id", "digest"}:
        raise ContractError(
            "guide must name only the registered artifact_id and digest before resolution"
        )
    artifact_id = guide["artifact_id"]
    digest = guide["digest"]
    if not isinstance(artifact_id, str) or not isinstance(digest, str):
        raise ContractError("guide artifact_id and digest must be strings")
    try:
        graph = load_graph(root)
        artifact = graph.artifacts.get(artifact_id)
        if artifact is None:
            raise ContractError(f"guide binding: unavailable: artifact {artifact_id}")
        if artifact.get("artifact_type") != "guide":
            raise ContractError(
                f"guide binding: unavailable: artifact {artifact_id} is not a guide"
            )
        if artifact.get("content_digest") != digest:
            raise ContractError(
                f"guide binding: digest_mismatch: artifact {artifact_id}"
            )
        binding = artifact_binding_projection(graph, artifact_id)
        effective = binding["effective_binding"]
        if not isinstance(effective, dict):
            raise ContractError(
                f"guide binding: unavailable: artifact {artifact_id} has no effective binding"
            )
        document_ref = effective.get("document_ref")
        document_ref_set = effective.get("document_ref_set")
        if not isinstance(document_ref, str) or not isinstance(document_ref_set, list):
            raise ContractError(
                f"guide binding: unavailable: artifact {artifact_id} binding is malformed"
            )
        locator = parse_document_ref(document_ref, "guide binding.document_ref")
        checkout_keys = (
            frozenset(item["repo_key"] for item in graph.repositories.values())
            if len(graph.repositories) == 1
            else frozenset()
        )
        repository_keys = {
            repo_id: item["repo_key"] for repo_id, item in graph.repositories.items()
        }
        resolved = read_bound_document_bytes(
            root,
            document_ref=document_ref,
            document_ref_set=document_ref_set,
            repo_keys_by_repo_id=repository_keys,
            checkout_repository_keys=checkout_keys,
        )
    except (GraphError, LedgerError, ValueError) as error:
        raise ContractError(f"guide binding: unavailable: {error}") from error
    if resolved.status != "bytes" or resolved.raw_bytes is None:
        raise ContractError(
            f"guide binding: unavailable: {artifact_id}/{resolved.status}"
        )
    if sha256_bytes(resolved.raw_bytes) != digest:
        raise ContractError(f"guide binding: digest_mismatch: artifact {artifact_id}")
    if not locator.revision.startswith("git:"):
        raise ContractError(
            f"guide binding: unavailable: artifact {artifact_id} is not Git-bound"
        )
    enriched = copy.deepcopy(request)
    assert isinstance(enriched, dict)
    enriched_guide = enriched["guide"]
    assert isinstance(enriched_guide, dict)
    enriched_guide["source_ref"] = f"{locator.revision}:{locator.path}"
    return enriched, resolved.raw_bytes


def source_bound_compiled_manifest_guide_bytes(
    root: Path, manifest: object
) -> bytes | None:
    """Re-resolve a compiled manifest's guide before a later consumer uses it.

    A compiled source-bound manifest is not self-authenticating merely because
    it contains a Git-looking source reference. Consumers must repeat the
    artifact-binding projection and compare the resulting effective binding
    with the stored proof before asking the pure manifest validator to parse
    its bytes.
    """

    if not isinstance(manifest, dict) or "guide" not in manifest:
        return None
    guide = manifest["guide"]
    if not isinstance(guide, dict):
        raise ContractError("compiled round manifest guide is malformed")
    artifact_id = guide.get("artifact_id")
    digest = guide.get("digest")
    if not isinstance(artifact_id, str) or not isinstance(digest, str):
        raise ContractError("compiled round manifest guide identity is malformed")
    resolved, guide_bytes = source_bound_guide_request(
        root,
        {"guide": {"artifact_id": artifact_id, "digest": digest}},
    )
    if guide_bytes is None or not isinstance(resolved, dict):
        raise ContractError(
            "compiled round manifest guide binding did not resolve bytes"
        )
    resolved_guide = resolved.get("guide")
    if resolved_guide != guide:
        raise ContractError(
            "compiled round manifest guide binding changed; recompile before local dispatch"
        )
    return guide_bytes


def parse_args(argv: list[str]) -> argparse.Namespace:
    """Parse one manifest compile request."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Compile planned readiness without dispatching or touching lineage."""

    args = parse_args(argv or sys.argv[1:])
    try:
        request = load_json(args.request)
        source_bound_request, guide_bytes = source_bound_guide_request(
            Path(args.root), request
        )
        manifest = compile_round_manifest(
            source_bound_request,
            guide_bytes=guide_bytes,
        )
        if args.output is None:
            print(json.dumps(manifest, ensure_ascii=False, sort_keys=True))
        else:
            output = prepare_external_output(Path(args.root), args.output)
            write_prepared_json(output, manifest)
            print(json.dumps({"status": "compiled", "manifest": str(output.path)}))
        return 0
    except ContractError as error:
        print(json.dumps({"status": "refused", "reason": str(error)}))
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
