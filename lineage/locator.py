"""One canonical parser for the portable document locator.

:func:`lineage.model.validate_document_ref` defines the locator *syntax* and
remains the single definition of it — this module calls it rather than
restating the grammar.  What syntax cannot give is the part that matters at
admission time: a locator is only a claim about where an artifact lives, and
nothing previously compared that claim to the revision actually being admitted.
An artifact could therefore be recorded at a revision it does not live at.

Binding is deliberately a write-time check performed by the ingress preflights.
Ledgers written before it existed are not retro-validated: an immutable event
cannot be repaired, and re-deriving old locators would turn a recorded fact
into a moving verdict.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .model import GraphError, validate_document_ref


@dataclass(frozen=True)
class DocumentLocator:
    """The decomposed parts of one syntactically valid ``document_ref``."""

    text: str
    repo_key: str
    revision: str
    path: str


def parse_document_ref(value: Any, label: str) -> DocumentLocator:
    """Validate locator syntax once, then return its parts.

    Absolute repository keys, host paths, ``..`` traversal, dynamic refs and
    every spelling of ``artifact://`` are rejected by the shared syntax check,
    so this is the only place that needs to know how a locator decomposes.
    """

    text = validate_document_ref(value, label)
    repository_locator, relative_path = text.removeprefix("repo:").rsplit(":", 1)
    repo_key, revision = repository_locator.rsplit("@", 1)
    return DocumentLocator(
        text=text, repo_key=repo_key, revision=revision, path=relative_path
    )


def bind_document_ref(
    value: Any,
    label: str,
    *,
    ref_set: Sequence[Mapping[str, Any]],
    repo_keys_by_repo_id: Mapping[str, str],
) -> DocumentLocator:
    """Require the locator to name one exact revision of the admitted ref set.

    The locator grammar carries a repository key and a revision but no
    component, so in a monorepo whose ref set has several entries it cannot say
    *which* component it belongs to.  The strongest binding that grammar
    supports is therefore: the locator's repository key must be the registered
    key of a repository in the admitted set, and its revision must equal the
    ``head`` of one of that repository's admitted refs.  That makes it
    impossible to record an artifact at a revision nobody admitted, while
    leaving which component of a multi-component repository it came from
    unbound — naming the component would need a locator syntax that does not
    exist yet.
    """

    locator = parse_document_ref(value, label)
    admitted_repo_ids = {
        repo_id
        for repo_id, repo_key in repo_keys_by_repo_id.items()
        if repo_key == locator.repo_key
    }
    candidates = [ref for ref in ref_set if ref.get("repo_id") in admitted_repo_ids]
    if not candidates:
        raise GraphError(f"DOCUMENT_REF_REPOSITORY_NOT_ADMITTED:{label}")
    if not any(ref.get("head") == locator.revision for ref in candidates):
        raise GraphError(f"DOCUMENT_REF_REVISION_NOT_ADMITTED:{label}")
    return locator
