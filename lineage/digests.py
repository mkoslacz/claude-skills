"""Single-file raw-byte digests for finalized artifacts.

This is what survives of the manifest-era ``snapshot`` module: one definition
of what an artifact's digest *is*.  The repo-wide manifest walker died in the
lean cutover (2026-07-31) — tree identity is a plain git commit SHA on a clean
tree now (:mod:`lineage.git_head`), and only finalized document bytes are
digested here.
"""

from __future__ import annotations

import hashlib
from pathlib import Path


class DigestError(ValueError):
    """A finalized artifact's bytes cannot be read or do not match."""


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def file_digest(path: Path | str) -> str:
    """Return the immutable raw-byte digest of a finalized artifact file."""

    try:
        return sha256_bytes(Path(path).read_bytes())
    except OSError as exc:
        raise DigestError(f"ARTIFACT_UNREADABLE:{Path(path).name}") from exc
