#!/usr/bin/env python3
"""Validation, bounded retrieval and index refresh for brain-memory session notes."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import yaml


SCHEMA = "brain-memory-session-quality-v1"
SUPPORTED_CONTRACTS = {2, 3}
SESSION_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-.+\.md$")
CUTOVER = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}$")
WORD = re.compile(r"[\w]+(?:-[\w]+)*", re.UNICODE)
LOCAL_REPO_REF = re.compile(
    r"^(?P<role>plan|report|change|verify):repo:"
    r"(?P<repo>[^@:\s]+)@(?P<revision>[^:\s]+)"
    r"(?::(?P<path>[^#]*))?(?:#(?P<fragment>.*))?$"
)
SAFE_REPO_NAME = re.compile(r"^[A-Za-z0-9._/-]+$")
SAFE_REVISION = re.compile(r"^[0-9A-Fa-f]{7,40}$")
PROFILE_BUDGETS = {"thin": 2_500, "durable": 12_000}
BASE_FIELDS: dict[str, str] = {
    "type": "ai-session",
    "session_contract": "integer",
    "date": "date",
    "occurred_at": "timestamp",
    "recorded_at": "timestamp",
    "tool": "claude|codex|chatgpt-work|openclaw",
    "capture": "manual|imported",
    "topic": "non-empty string",
    "outcome": "done|partial|abandoned",
    "retrieval": "string list",
    "artifacts": "string list",
    "source_refs": "string list",
    "canonical_files": "string list",
    "decision_ids": "string list",
}
CONTRACT3_FIELDS: dict[str, str] = {
    "record_type": (
        "implementation-guide|implementation-report|implementation|verification|"
        "release|decision|audit|investigation|configuration"
    ),
    "delivery_state": (
        "planned|implemented|partial|verified|merged|deployed|blocked|superseded|"
        "not-applicable"
    ),
    "semantic_summary": "non-empty string",
    "provenance_refs": "string list",
}
ALLOWED_STATES = {
    "implementation-guide": {"planned", "blocked", "superseded"},
    "implementation-report": {"implemented", "partial", "blocked", "superseded"},
    "implementation": {
        "implemented",
        "verified",
        "partial",
        "blocked",
        "superseded",
    },
    "verification": {"verified", "partial", "blocked", "superseded"},
    "release": {"merged", "deployed", "partial", "blocked", "superseded"},
    "configuration": {
        "planned",
        "implemented",
        "verified",
        "deployed",
        "blocked",
        "superseded",
    },
    "decision": {"not-applicable", "superseded"},
    "audit": {"not-applicable", "superseded"},
    "investigation": {"not-applicable", "superseded"},
}
DELIVERY_TYPES = {
    "implementation-guide",
    "implementation-report",
    "implementation",
    "verification",
    "release",
    "configuration",
}


class FrontmatterError(ValueError):
    """A frontmatter block cannot be safely interpreted."""


class DuplicateKeyError(FrontmatterError):
    """A YAML mapping repeats a key."""


class UniqueKeySafeLoader(yaml.SafeLoader):  # type: ignore[misc]
    """SafeLoader variant that refuses duplicate mapping keys."""


def _construct_unique_mapping(
    loader: UniqueKeySafeLoader, node: yaml.nodes.Node, deep: bool = False
) -> dict[Any, Any]:
    if not isinstance(node, yaml.nodes.MappingNode):
        raise FrontmatterError("YAML mapping tag requires a mapping node")
    loader.flatten_mapping(node)
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in result
        except TypeError as exc:
            raise FrontmatterError("unhashable YAML mapping key") from exc
        if duplicate:
            mark = key_node.start_mark
            raise DuplicateKeyError(
                f"duplicate key {key!r} at line {mark.line + 1}, column {mark.column + 1}"
            )
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


@dataclass(frozen=True)
class SessionNote:
    path: Path
    frontmatter: dict[str, Any]
    body: str
    byte_count: int

    @property
    def ref(self) -> str:
        return f"vault:AI/Sessions/{self.path.name}"


def _read_frontmatter(path: Path, *, include_body: bool = True) -> SessionNote:
    """Read one frontmatter block; never read an index body accidentally."""
    try:
        with path.open("rb") as handle:
            first = handle.readline()
            if first.rstrip(b"\r\n") != b"---":
                raise FrontmatterError("missing opening --- delimiter")
            lines: list[str] = []
            frontmatter_bytes = 0
            for line in handle:
                if line.rstrip(b"\r\n") == b"---":
                    break
                frontmatter_bytes += len(line)
                if frontmatter_bytes > 131_072:
                    raise FrontmatterError("frontmatter exceeds 131072 bytes")
                lines.append(line.decode("utf-8"))
            else:
                raise FrontmatterError("missing closing --- delimiter")
            body = (
                handle.read().decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
                if include_body
                else ""
            )
    except UnicodeError as exc:
        raise FrontmatterError(f"invalid UTF-8: {exc}") from exc
    block = "".join(lines)
    try:
        loaded = yaml.load(block, Loader=UniqueKeySafeLoader)
    except (yaml.YAMLError, ValueError, OverflowError) as exc:
        raise FrontmatterError(str(exc)) from exc
    except (AttributeError, IndexError, KeyError) as exc:
        raise FrontmatterError("invalid explicitly typed YAML scalar") from exc
    if not isinstance(loaded, dict):
        raise FrontmatterError("frontmatter must be a YAML mapping")
    if not all(isinstance(key, str) for key in loaded):
        raise FrontmatterError("frontmatter keys must be strings")
    return SessionNote(path, loaded, body, path.stat().st_size)


def _date_text(value: object) -> str | None:
    if isinstance(value, dt.datetime):
        return value.date().isoformat()
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value).isoformat()
        except ValueError:
            return None
    return None


def _timestamp_text(value: object) -> str | None:
    if isinstance(value, dt.datetime):
        return value.isoformat()
    if not isinstance(value, str) or "T" not in value:
        return None
    try:
        return dt.datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except ValueError:
        return None


def _string_list(value: object) -> bool:
    return isinstance(value, list) and all(
        isinstance(item, str) and bool(item.strip()) for item in value
    )


def _valid_field(name: str, value: object, contract: int) -> bool:
    if name == "type":
        return value == "ai-session"
    if name == "session_contract":
        return (
            isinstance(value, int) and not isinstance(value, bool) and value == contract
        )
    if name == "date":
        return _date_text(value) is not None
    if name in {"occurred_at", "recorded_at"}:
        return _timestamp_text(value) is not None
    if name == "tool":
        return value in {"claude", "codex", "chatgpt-work", "openclaw"}
    if name == "capture":
        return value in {"manual", "imported"}
    if name == "outcome":
        return value in {"done", "partial", "abandoned"}
    if name == "record_type":
        return isinstance(value, str) and value in ALLOWED_STATES
    if name == "delivery_state":
        return isinstance(value, str) and any(
            value in states for states in ALLOWED_STATES.values()
        )
    if name in {"topic", "semantic_summary"}:
        return isinstance(value, str) and bool(value.strip())
    return _string_list(value)


def _issue(
    severity: str,
    code: str,
    message: str,
    *,
    note: str | None = None,
) -> dict[str, str]:
    result = {"severity": severity, "code": code, "message": message}
    if note is not None:
        result["note"] = note
    return result


def _has_heading(body: str, heading: str) -> bool:
    return heading in {line.rstrip() for line in body.splitlines()}


def _routing_rows(body: str) -> int:
    inside = False
    rows = 0
    for line in body.splitlines():
        if line.rstrip() == "## Routing pamięci":
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside and line.startswith("|"):
            rows += 1
    return rows


def _has_backlog_dump(body: str) -> bool:
    run = 0
    for line in body.splitlines():
        if not line.startswith("|"):
            run = 0
            continue
        first = line.strip().strip("|").split("|", 1)[0].strip().strip("`")
        if re.fullmatch(r"(?:[A-Za-z0-9_./-]+#)?[A-Z][A-Z]+-\d+", first):
            run += 1
            if run >= 4:
                return True
        else:
            run = 0
    return False


def _safe_relative_path(value: str) -> str | None:
    if not value or "\\" in value or "\x00" in value:
        return None
    candidate = PurePosixPath(value)
    if candidate.is_absolute() or any(
        part in {"", ".", ".."} for part in candidate.parts
    ):
        return None
    return candidate.as_posix()


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _resolve_repo_ref(value: str, repo_roots: dict[str, Path]) -> dict[str, Any]:
    matched = LOCAL_REPO_REF.fullmatch(value)
    if matched is None:
        return {
            "ref": value,
            "role": value.split(":", 1)[0] if ":" in value else None,
            "status": "unavailable-evidence",
            "verified": False,
        }
    role = matched.group("role")
    repo_name = matched.group("repo")
    revision = matched.group("revision")
    raw_path = matched.group("path") or ""
    if SAFE_REPO_NAME.fullmatch(repo_name) is None:
        return {
            "ref": value,
            "role": role,
            "status": "unsafe-repository",
            "verified": False,
        }
    if SAFE_REVISION.fullmatch(revision) is None:
        status = (
            "unresolved-revision"
            if re.fullmatch(r"[A-Za-z0-9._/-]+", revision)
            else "unsafe-revision"
        )
        return {"ref": value, "role": role, "status": status, "verified": False}
    relative = _safe_relative_path(raw_path) if raw_path else None
    if raw_path and relative is None:
        return {
            "ref": value,
            "role": role,
            "status": "unsafe-path",
            "verified": False,
        }
    repo = repo_roots.get(repo_name)
    if repo is None or not repo.is_dir():
        return {
            "ref": value,
            "role": role,
            "status": "unresolved-repository",
            "repository": repo_name,
            "verified": False,
        }
    inside = _git(repo, "rev-parse", "--is-inside-work-tree")
    if inside.returncode != 0 or inside.stdout.strip() != "true":
        return {
            "ref": value,
            "role": role,
            "status": "repository-not-git",
            "repository": repo_name,
            "verified": False,
        }
    resolved = _git(repo, "rev-parse", "--verify", f"{revision}^{{commit}}")
    if resolved.returncode != 0:
        return {
            "ref": value,
            "role": role,
            "status": "invalid-git-object",
            "repository": repo_name,
            "verified": False,
        }
    commit = resolved.stdout.strip()
    if not relative and role in {"plan", "report", "verify"}:
        return {
            "ref": value,
            "role": role,
            "status": "missing-report-path",
            "repository": repo_name,
            "commit": commit,
            "verified": False,
        }
    if relative:
        found = _git(repo, "cat-file", "-t", f"{commit}:{relative}")
        object_type = found.stdout.strip()
        allowed_types = {"blob", "tree"} if role == "change" else {"blob"}
        if found.returncode != 0 or object_type not in allowed_types:
            return {
                "ref": value,
                "role": role,
                "status": "missing-report"
                if role in {"plan", "report", "verify"}
                else "missing-path",
                "repository": repo_name,
                "commit": commit,
                "path": relative,
                "verified": False,
            }
    else:
        object_type = "commit"
    return {
        "ref": value,
        "role": role,
        "status": "verified-local",
        "repository": repo_name,
        "commit": commit,
        "path": relative or None,
        "object_type": object_type,
        "verified": True,
    }


def _session_ref(value: str) -> str | None:
    text = value.strip().strip("[]")
    if text.startswith("vault:"):
        text = text.removeprefix("vault:")
    if not text.startswith("AI/Sessions/"):
        return None
    relative = _safe_relative_path(text)
    if relative is None or not SESSION_NAME.fullmatch(PurePosixPath(relative).name):
        return None
    return f"vault:{relative}"


def _resolve_vault_ref(value: str, vault: Path) -> dict[str, Any] | None:
    if not value.startswith("vault:"):
        return None
    raw = value.removeprefix("vault:")
    relative = _safe_relative_path(raw)
    if relative is None:
        return {
            "ref": value,
            "role": "vault",
            "status": "unsafe-path",
            "verified": False,
        }
    target = vault / PurePosixPath(relative)
    try:
        target.resolve(strict=False).relative_to(vault.resolve())
    except ValueError:
        return {
            "ref": value,
            "role": "vault",
            "status": "unsafe-path",
            "verified": False,
        }
    return {
        "ref": value,
        "role": "vault",
        "status": "verified-local" if target.is_file() else "missing-vault-path",
        "path": relative,
        "verified": target.is_file(),
    }


def resolve_provenance(
    note: SessionNote, vault: Path, repo_roots: dict[str, Path]
) -> dict[str, Any]:
    raw = note.frontmatter.get("provenance_refs", [])
    if not _string_list(raw):
        return {"state": "invalid", "refs": [], "verified_count": 0}
    refs: list[dict[str, Any]] = []
    for value in raw:
        assert isinstance(value, str)
        vault_result = _resolve_vault_ref(value, vault)
        refs.append(vault_result or _resolve_repo_ref(value, repo_roots))
    invalid_states = {
        "unsafe-repository",
        "unsafe-revision",
        "unsafe-path",
        "invalid-git-object",
        "missing-report",
        "missing-report-path",
        "missing-path",
        "missing-vault-path",
        "repository-not-git",
    }
    verified = sum(bool(item["verified"]) for item in refs)
    if any(item["status"] in invalid_states for item in refs):
        state = "invalid"
    elif verified == len(refs) and refs:
        state = "supported"
    elif verified:
        state = "partial"
    elif refs:
        state = "unresolved"
    else:
        state = "none"
    return {"state": state, "refs": refs, "verified_count": verified}


def _delivery_binding(note: SessionNote, provenance: dict[str, Any]) -> dict[str, Any]:
    state = note.frontmatter.get("delivery_state")
    required: dict[str, set[str]] = {
        "planned": {"plan"},
        "implemented": {"change", "report"},
        "verified": {"verify"},
        "merged": {"change", "report"},
        "deployed": {"live"},
    }
    roles = required.get(state) if isinstance(state, str) else None
    if roles is None:
        return {"state": "not-required", "required_roles": []}
    if provenance["state"] == "invalid":
        return {
            "state": "invalid",
            "required_roles": sorted(roles),
            "supporting_refs": [],
        }
    supporting = [
        item["ref"]
        for item in provenance["refs"]
        if item.get("verified") is True and item.get("role") in roles
    ]
    return {
        "state": "supported" if supporting else "unresolved",
        "required_roles": sorted(roles),
        "supporting_refs": supporting,
    }


def _reuse_evidence(note: SessionNote, known_refs: set[str]) -> dict[str, Any]:
    frontmatter = note.frontmatter
    has_refs = "reused_refs" in frontmatter
    has_effect = "reuse_effect" in frontmatter
    if not has_refs and not has_effect:
        return {"state": "absent", "refs": [], "effect": None}
    refs = frontmatter.get("reused_refs")
    effect = frontmatter.get("reuse_effect")
    if not has_refs or not has_effect or not _string_list(refs) or not refs:
        return {
            "state": "invalid",
            "refs": refs if isinstance(refs, list) else [],
            "effect": effect,
        }
    if not isinstance(effect, str) or not effect.strip():
        return {"state": "invalid", "refs": refs, "effect": effect}
    normalized = [_session_ref(value) for value in refs]
    if any(value is None for value in normalized):
        return {"state": "invalid", "refs": refs, "effect": effect}
    session_refs = [value for value in normalized if value is not None]
    if note.ref in session_refs or any(
        value not in known_refs for value in session_refs
    ):
        return {"state": "unresolved", "refs": session_refs, "effect": effect}
    return {"state": "evidence-backed", "refs": session_refs, "effect": effect.strip()}


def _validate_note(
    note: SessionNote,
    contract: int,
    vault: Path,
    repo_roots: dict[str, Path],
    known_refs: set[str],
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    issues: list[dict[str, str]] = []
    name = note.path.name
    fields = {**BASE_FIELDS, **(CONTRACT3_FIELDS if contract >= 3 else {})}
    for field, expected in fields.items():
        if field not in note.frontmatter or not _valid_field(
            field, note.frontmatter.get(field), contract
        ):
            issues.append(
                _issue(
                    "fail",
                    "invalid-field",
                    f"brak lub niepoprawne pole {field} (oczekiwano {expected})",
                    note=name,
                )
            )
    issues.extend(
        _issue("fail", "missing-section", f"brak {heading}", note=name)
        for heading in ("## Cel", "## Co ustalono", "## Routing pamięci")
        if not _has_heading(note.body, heading)
    )
    if _routing_rows(note.body) < 3:
        issues.append(
            _issue(
                "fail",
                "empty-routing",
                "## Routing pamięci nie ma tabeli i co najmniej jednego wpisu",
                note=name,
            )
        )
    decision_ids = note.frontmatter.get("decision_ids")
    if (
        _string_list(decision_ids)
        and decision_ids
        and not _has_heading(note.body, "## Decyzje")
    ):
        issues.append(
            _issue(
                "fail", "missing-decisions", "decision_ids wymaga ## Decyzje", note=name
            )
        )
    record_type = note.frontmatter.get("record_type")
    delivery_state = note.frontmatter.get("delivery_state")
    if isinstance(record_type, str) and isinstance(delivery_state, str):
        allowed = ALLOWED_STATES.get(record_type)
        if allowed is not None and delivery_state not in allowed:
            issues.append(
                _issue(
                    "fail",
                    "invalid-delivery-pair",
                    f"niedozwolona para record_type: {record_type} / delivery_state: {delivery_state}",
                    note=name,
                )
            )
    if record_type in DELIVERY_TYPES and not _has_heading(
        note.body, "## Stan wykonania i provenance"
    ):
        issues.append(
            _issue(
                "fail",
                "missing-provenance-section",
                f"record_type: {record_type} wymaga ## Stan wykonania i provenance",
                note=name,
            )
        )
    artifacts = note.frontmatter.get("artifacts")
    if (
        _string_list(artifacts)
        and artifacts
        and not _has_heading(note.body, "## Co powstało")
    ):
        issues.append(
            _issue(
                "fail",
                "missing-artifacts-section",
                "niepuste artifacts wymaga ## Co powstało",
                note=name,
            )
        )
    profile = note.frontmatter.get("receipt_profile")
    if profile is not None:
        if not isinstance(profile, str) or profile not in PROFILE_BUDGETS:
            issues.append(
                _issue(
                    "warn",
                    "unknown-profile",
                    f"nieznany receipt_profile: {profile}; pomijam budżet",
                    note=name,
                )
            )
        elif note.byte_count > PROFILE_BUDGETS[profile]:
            issues.append(
                _issue(
                    "warn",
                    "profile-over-budget",
                    f"profil {profile} ma budżet {PROFILE_BUDGETS[profile]} B, a wpis ma {note.byte_count} B",
                    note=name,
                )
            )
    if _has_backlog_dump(note.body):
        issues.append(
            _issue(
                "warn",
                "backlog-dump",
                "zrzut backlogu — zacytuj raport i identyfikatory zamiast kopiować tabelę findingów",
                note=name,
            )
        )
    if (
        re.search(r"preferencj|korekt", note.body, re.IGNORECASE)
        and "AI/Working-Agreement" not in note.body
    ):
        issues.append(
            _issue(
                "warn",
                "unrouted-preference",
                "wygląda na preferencję/korektę bez śladu routingu do AI/Working-Agreement",
                note=name,
            )
        )
    provenance: dict[str, Any] = (
        resolve_provenance(note, vault, repo_roots)
        if contract >= 3
        else {
            "state": "none",
            "refs": [],
            "verified_count": 0,
        }
    )
    issues.extend(
        _issue(
            "fail",
            "invalid-provenance",
            f"provenance {result['status']}: {result['ref']}",
            note=name,
        )
        for result in provenance["refs"]
        if result["status"]
        in {
            "unsafe-repository",
            "unsafe-revision",
            "unsafe-path",
            "invalid-git-object",
            "missing-report",
            "missing-report-path",
            "missing-path",
            "missing-vault-path",
            "repository-not-git",
        }
    )
    reuse = _reuse_evidence(note, known_refs)
    if reuse["state"] in {"invalid", "unresolved"}:
        issues.append(
            _issue(
                "fail",
                "invalid-reuse-evidence",
                f"reuse evidence: {reuse['state']}",
                note=name,
            )
        )
    delivery_binding = _delivery_binding(note, provenance)
    effective = delivery_state
    if delivery_binding["state"] in {"invalid", "unresolved"}:
        effective = f"{delivery_state}-unresolved"
    return issues, {
        "ref": note.ref,
        "declared_delivery_state": delivery_state,
        "effective_delivery_state": effective,
        "delivery_binding": delivery_binding,
        "provenance": provenance,
        "reuse": reuse,
    }


def validate_vault(
    vault: Path,
    *,
    since: str | None = None,
    note_name: str | None = None,
    repo_roots: dict[str, Path] | None = None,
) -> dict[str, Any]:
    repo_roots = repo_roots or {}
    report: dict[str, Any] = {
        "schema": SCHEMA,
        "operation": "validate",
        "vault": str(vault),
        "status": "ok",
        "issues": [],
        "notes": [],
    }
    session_dir = vault / "AI" / "Sessions"
    if not vault.is_dir():
        report["status"] = "blocked"
        report["issues"] = [
            _issue("fail", "vault-unavailable", f"vault unavailable: {vault}")
        ]
        return report
    if not session_dir.is_dir():
        report["status"] = "blocked"
        report["issues"] = [
            _issue("fail", "sessions-unavailable", f"brak katalogu {session_dir}")
        ]
        return report
    manifest_path = session_dir / "__manifest.md"
    try:
        manifest = _read_frontmatter(manifest_path, include_body=False)
    except (OSError, FrontmatterError) as exc:
        report["status"] = "blocked"
        report["issues"] = [_issue("fail", "manifest-yaml", f"manifest YAML: {exc}")]
        return report
    contract = manifest.frontmatter.get("session_contract")
    if not isinstance(contract, int) or isinstance(contract, bool):
        report["status"] = "warning"
        report["issues"] = [
            _issue(
                "warn",
                "contract-missing",
                "manifest nie deklaruje session_contract; pomijam walidację treści",
            )
        ]
        return report
    report["contract"] = contract
    if contract not in SUPPORTED_CONTRACTS:
        report["status"] = "warning"
        report["issues"] = [
            _issue(
                "warn",
                "contract-unknown",
                f"manifest deklaruje session_contract: {contract}, którego ten linter nie zna; pomijam walidację",
            )
        ]
        return report
    raw_cutover = manifest.frontmatter.get("session_contract_cutover")
    cutover = (
        raw_cutover
        if isinstance(raw_cutover, str) and CUTOVER.fullmatch(raw_cutover)
        else None
    )
    issues: list[dict[str, str]] = []
    if raw_cutover is not None and cutover is None:
        issues.append(
            _issue(
                "warn",
                "invalid-cutover",
                f"niepoprawny session_contract_cutover: {raw_cutover}; traktuję jak brak",
            )
        )
    window = cutover
    if since is not None and (window is None or since > window):
        window = since
    report["cutover"] = cutover
    report["window"] = window
    paths = sorted(
        path for path in session_dir.glob("*.md") if SESSION_NAME.fullmatch(path.name)
    )
    known_refs = {f"vault:AI/Sessions/{path.name}" for path in paths}
    if note_name is not None:
        report["note"] = note_name
        if (
            since is not None
            or SESSION_NAME.fullmatch(note_name) is None
            or session_dir / note_name not in paths
            or (session_dir / note_name).is_symlink()
        ):
            report["status"] = "blocked"
            report["issues"] = [
                _issue(
                    "fail",
                    "invalid-note-selector",
                    "--note requires one existing session basename and excludes --since",
                )
            ]
            return report
        paths = [session_dir / note_name]
    parsed: dict[Path, SessionNote] = {}
    yaml_errors = 0
    for path in paths:
        try:
            parsed[path] = _read_frontmatter(path)
        except (OSError, FrontmatterError) as exc:
            yaml_errors += 1
            issues.append(
                _issue(
                    "warn"
                    if note_name is None
                    and window is not None
                    and path.name[:15] < window
                    else "fail",
                    "invalid-yaml",
                    f"niepoprawny YAML: {exc}",
                    note=path.name,
                )
            )
    current = historical = legacy = 0
    provenance_counts: dict[str, int] = {
        "supported": 0,
        "partial": 0,
        "unresolved": 0,
        "invalid": 0,
        "none": 0,
    }
    for path in paths:
        stamp = path.name[:15]
        if note_name is None and window is not None and stamp < window:
            historical += 1
            continue
        note = parsed.get(path)
        if note is None:
            continue
        if note.frontmatter.get("session_contract") != contract:
            if window is not None or note_name is not None:
                issues.append(
                    _issue(
                        "fail",
                        "contract-mismatch",
                        f"oczekiwany jest session_contract: {contract} (window={window}, note={note_name})",
                        note=path.name,
                    )
                )
            else:
                legacy += 1
            continue
        current += 1
        note_issues, detail = _validate_note(
            note, contract, vault, repo_roots, known_refs
        )
        issues.extend(note_issues)
        provenance_counts[detail["provenance"]["state"]] += 1
        report["notes"].append(detail)
    unmatched = sum(
        1
        for path in session_dir.glob("*.md")
        if path.name != "__manifest.md" and not SESSION_NAME.fullmatch(path.name)
    )
    if historical:
        issues.append(
            _issue(
                "warn",
                "historical-notes",
                f"{historical} wpisów sprzed {window} jest historycznych (append-only, nie walidowane)",
            )
        )
    if legacy:
        issues.append(
            _issue(
                "warn",
                "legacy-notes",
                f"{legacy} wpisów poza kontraktem {contract} (pozostawione append-only)",
            )
        )
    if unmatched and note_name is None:
        issues.append(
            _issue(
                "warn",
                "unmatched-files",
                f"pominięto {unmatched} plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md)",
            )
        )
    report["issues"] = issues
    report["counts"] = {
        "session_files": len(paths),
        "parsed": len(parsed),
        "yaml_errors": yaml_errors,
        "current_contract": current,
        "historical": historical,
        "legacy": legacy,
        "unmatched": unmatched,
        "provenance": provenance_counts,
    }
    if any(issue["severity"] == "fail" for issue in issues):
        report["status"] = "invalid"
    elif issues:
        report["status"] = "warning"
    return report


def doctor_lines(report: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    contract = report.get("contract")
    if isinstance(contract, int) and contract in SUPPORTED_CONTRACTS:
        lines.append(f"OK   sesje: manifest deklaruje session_contract: {contract}")
        window = report.get("window")
        if report.get("note"):
            lines.append(f"OK   sesje: zakres jednego wpisu {report['note']}")
        elif window:
            lines.append(f"OK   sesje: okno walidacji kontraktu {contract} od {window}")
        else:
            lines.append(
                "WARN sesje: manifest nie deklaruje cutoveru; walidowane są tylko wpisy "
                f"same deklarujące kontrakt {contract}"
            )
    for issue in report.get("issues", []):
        severity = "FAIL" if issue["severity"] == "fail" else "WARN"
        note = f"sesja {issue['note']}: " if "note" in issue else "sesje: "
        lines.append(f"{severity} {note}{issue['message']}")
    counts = report.get("counts")
    if isinstance(counts, dict):
        provenance = counts["provenance"]
        unresolved = provenance["partial"] + provenance["unresolved"]
        if unresolved:
            lines.append(
                "WARN sesje: provenance unresolved/partial: "
                f"{unresolved}; unavailable evidence is not verified"
            )
        lines.append(
            f"OK   sesje: sprawdzono {counts['session_files']} wpisów; "
            f"kontrakt {contract}: {counts['current_contract']}; "
            f"YAML invalid: {counts['yaml_errors']}"
        )
    return lines


def _parse_date(value: object) -> dt.date | None:
    text = _date_text(value)
    return dt.date.fromisoformat(text) if text else None


def _index_status(
    vault: Path, notes: list[SessionNote], *, actual_count: int | None = None
) -> dict[str, Any]:
    counted = len(notes) if actual_count is None else actual_count
    index = vault / "AI" / "Sessions" / "__index.md"
    if not index.is_file():
        return {
            "state": "missing",
            "actual_notes": counted,
            "declared_notes": None,
            "body_read": False,
        }
    try:
        parsed = _read_frontmatter(index, include_body=False)
    except (OSError, FrontmatterError) as exc:
        return {
            "state": "malformed",
            "actual_notes": counted,
            "declared_notes": None,
            "error": str(exc),
            "body_read": False,
        }
    declared = parsed.frontmatter.get("notes")
    generated = _parse_date(parsed.frontmatter.get("generated"))
    newest = max(
        (_parse_date(note.frontmatter.get("date")) for note in notes),
        default=None,
        key=lambda value: value or dt.date.min,
    )
    drift = (
        counted - declared
        if isinstance(declared, int) and not isinstance(declared, bool)
        else None
    )
    stale = (
        drift != 0 or generated is None or (newest is not None and generated < newest)
    )
    return {
        "state": "stale" if stale else "current",
        "actual_notes": counted,
        "declared_notes": declared if isinstance(declared, int) else None,
        "note_drift": drift,
        "generated": generated.isoformat() if generated else None,
        "newest_note": newest.isoformat() if newest else None,
        "body_read": False,
    }


def _index_cell(value: object) -> str:
    if not isinstance(value, str):
        return ""
    return (
        " ".join(value.split())
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace("|", "&#124;")
        .replace("\\", "&#92;")
        .replace("`", "&#96;")
    )


def _index_topic(note: SessionNote) -> str:
    metadata = note.frontmatter
    retrieval = metadata.get("retrieval")
    slug = re.fullmatch(
        r"\d{4}-\d{2}-\d{2}-\d{4}-[^-]+-([^-]+)(?:-.*)?\.md", note.path.name
    )
    return (
        _index_cell(metadata.get("topic"))
        or (
            _index_cell(retrieval[0])
            if isinstance(retrieval, list) and retrieval
            else ""
        )
        or (_index_cell(slug[1]) if slug else "")
        or "Nieprzypisane"
    )


def _index_row(note: SessionNote) -> str:
    metadata = note.frontmatter
    kind = " / ".join(
        filter(
            None,
            (
                _index_cell(metadata.get(key))
                for key in ("record_type", "delivery_state")
            ),
        )
    )
    supersedes = metadata.get("supersedes")
    if isinstance(supersedes, list):
        supersedes = ", ".join(item for item in supersedes if isinstance(item, str))
    cells = (
        _index_cell(note.path.name),
        _date_text(metadata.get("date")) or "",
        kind,
        _index_cell(metadata.get("semantic_summary")),
        _index_cell(supersedes),
    )
    return "| " + " | ".join(cells) + " |"


def refresh_index(
    vault: Path, *, if_stale: bool, lag_threshold: int, recent_limit: int, dry_run: bool
) -> dict[str, Any]:
    sessions = vault / "AI" / "Sessions"
    notes: list[SessionNote] = []
    malformed: dict[str, str] = {}
    for path in sorted(sessions.iterdir()):
        if (
            path.name in {"__index.md", "__manifest.md"}
            or path.suffix != ".md"
            or not path.is_file()
            or path.is_symlink()
        ):
            continue
        try:
            notes.append(_read_frontmatter(path, include_body=False))
        except (FrontmatterError, OSError) as exc:
            malformed[path.name] = str(exc)
            notes.append(SessionNote(path, {}, "", 0))
    drift = _index_status(vault, notes)
    lag = drift.get("note_drift")
    skip = (
        if_stale
        and lag is not None
        and drift["declared_notes"] >= 0
        and lag < lag_threshold
    )
    result: dict[str, Any] = {
        "status": "skipped" if skip else "dry-run" if dry_run else "written",
        "notes": len(notes),
        "lag": lag,
        "malformed_count": len(malformed),
        "malformed": malformed,
    }
    if skip or dry_run:
        return result
    notes.sort(
        key=lambda note: (
            _parse_date(note.frontmatter.get("date")) or dt.date.min,
            note.path.name,
        ),
        reverse=True,
    )
    clusters: dict[str, list[str]] = {}
    recent: list[str] = []
    for note in notes:
        cluster = "Nieprzypisane" if note.path.name in malformed else _index_topic(note)
        row = _index_row(note)
        clusters.setdefault(cluster, []).append(row)
        if len(recent) < recent_limit:
            recent.append(row)
    lines = [
        "---",
        "kind: session-index",
        f"notes: {len(notes)}",
        f"generated: {dt.date.today()}",
        "generated_by: memory-curate",
        "---",
    ]
    for cluster, rows in [*clusters.items(), ("Recent", recent)]:
        heading = (
            "&#82;ecent" if cluster == "Recent" and rows is not recent else cluster
        )
        lines.extend(
            (
                "",
                f"## {heading}",
                "",
                "| Note | Date | record_type / delivery_state | What it settles | Supersedes |",
                "| --- | --- | --- | --- | --- |",
                *rows,
            )
        )
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=sessions, delete=False
        ) as handle:
            temp = Path(handle.name)
            handle.write("\n".join(lines) + "\n")
        os.replace(temp, sessions / "__index.md")
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
    return result


def _current_state_status(vault: Path) -> dict[str, Any]:
    path = vault / "AI" / "Current-State.md"
    if not path.is_file():
        return {"state": "unavailable"}
    try:
        note = _read_frontmatter(path, include_body=False)
    except (OSError, FrontmatterError) as exc:
        return {"state": "malformed", "error": str(exc)}
    updated = _parse_date(note.frontmatter.get("updated"))
    snapshot = _parse_date(note.frontmatter.get("snapshot_date"))
    lag = (updated - snapshot).days if updated and snapshot else None
    return {
        "state": "stale"
        if lag is not None and lag > 0
        else "current"
        if lag == 0
        else "unknown",
        "updated": updated.isoformat() if updated else None,
        "snapshot_date": snapshot.isoformat() if snapshot else None,
        "snapshot_lag_days": lag,
        "body_read": False,
    }


def _terms(query: str) -> list[str]:
    return list(dict.fromkeys(term.casefold() for term in WORD.findall(query)))


def _search_score(note: SessionNote, terms: list[str]) -> int:
    frontmatter = note.frontmatter
    priority = " ".join(
        str(frontmatter.get(field, ""))
        for field in ("topic", "semantic_summary", "retrieval", "decision_ids")
    ).casefold()
    complete = f"{priority}\n{note.body.casefold()}"
    if not all(term in complete for term in terms):
        return 0
    return sum(5 if term in priority else 1 for term in terms)


def _supersession_map(notes: list[SessionNote]) -> dict[str, list[str]]:
    inbound: dict[str, list[str]] = {}
    for note in notes:
        values = note.frontmatter.get("supersedes", [])
        if not _string_list(values):
            continue
        for value in values:
            assert isinstance(value, str)
            target = _session_ref(value)
            if target is not None:
                inbound.setdefault(target, []).append(note.ref)
    return {key: sorted(value) for key, value in inbound.items()}


def _ranked_projection(
    notes: list[SessionNote], terms: list[str], inbound: dict[str, list[str]]
) -> tuple[list[tuple[int, SessionNote, str]], int]:
    by_ref = {note.ref: note for note in notes}
    direct_scores = {
        note.ref: score for note in notes if (score := _search_score(note, terms)) > 0
    }
    scores = dict(direct_scores)
    pending = list(direct_scores)
    while pending:
        target = pending.pop()
        for successor in inbound.get(target, []):
            if successor not in by_ref or scores.get(successor, 0) >= scores[target]:
                continue
            scores[successor] = scores[target]
            pending.append(successor)
    ranked = sorted(
        (
            (
                score,
                by_ref[ref],
                "direct" if ref in direct_scores else "supersession",
            )
            for ref, score in scores.items()
        ),
        key=lambda item: (
            item[0],
            _parse_date(item[1].frontmatter.get("date")) or dt.date.min,
            item[1].path.name,
        ),
        reverse=True,
    )
    return ranked, len(direct_scores)


def _result_item(
    note: SessionNote,
    *,
    match_route: str,
    inbound: dict[str, list[str]],
    vault: Path,
    repo_roots: dict[str, Path],
    known_refs: set[str],
    today: dt.date,
    stale_days: int,
    remaining_bytes: int,
) -> tuple[dict[str, Any] | None, int]:
    note_date = _parse_date(note.frontmatter.get("date"))
    age = (today - note_date).days if note_date else None
    freshness = "unknown" if age is None else "stale" if age > stale_days else "fresh"
    provenance = resolve_provenance(note, vault, repo_roots)
    delivery_binding = _delivery_binding(note, provenance)
    reuse = _reuse_evidence(note, known_refs)
    superseded_by = inbound.get(note.ref, [])
    if superseded_by:
        answer_status = "superseded"
    elif freshness == "stale":
        answer_status = "stale"
    elif provenance["state"] == "supported" and delivery_binding["state"] in {
        "not-required",
        "supported",
    }:
        answer_status = "current-supported"
    else:
        answer_status = "current-unresolved"
    summary = (
        note.frontmatter.get("semantic_summary") or note.frontmatter.get("topic") or ""
    )
    item = {
        "ref": note.ref,
        "match_route": match_route,
        "date": note_date.isoformat() if note_date else None,
        "topic": note.frontmatter.get("topic"),
        "summary": "",
        "answer_status": answer_status,
        "freshness": {"state": freshness, "age_days": age},
        "supersession": {
            "state": "superseded" if superseded_by else "active",
            "superseded_by": superseded_by,
        },
        "provenance": provenance,
        "delivery_binding": delivery_binding,
        "reuse": reuse,
    }
    used = len(json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode())
    if used > remaining_bytes:
        return None, 0
    summary_text = str(summary)
    low, high = 0, len(summary_text)
    while low < high:
        middle = (low + high + 1) // 2
        size = len(json.dumps(summary_text[:middle], ensure_ascii=False).encode()) - 2
        if used + size <= remaining_bytes:
            low = middle
        else:
            high = middle - 1
    item["summary"] = summary_text[:low]
    used += len(json.dumps(summary_text[:low], ensure_ascii=False).encode()) - 2
    return item, used


def retrieve(
    vault: Path,
    query: str,
    *,
    max_results: int = 5,
    max_bytes: int = 12_000,
    stale_days: int = 45,
    repo_roots: dict[str, Path] | None = None,
    today: dt.date | None = None,
) -> dict[str, Any]:
    repo_roots = repo_roots or {}
    terms = _terms(query)
    if not vault.is_dir():
        return {
            "schema": SCHEMA,
            "operation": "retrieve",
            "status": "blocked",
            "reason": "vault-unavailable",
            "vault": str(vault),
        }
    if not terms:
        return {
            "schema": SCHEMA,
            "operation": "retrieve",
            "status": "blocked",
            "reason": "empty-query",
            "vault": str(vault),
        }
    session_dir = vault / "AI" / "Sessions"
    if not session_dir.is_dir():
        return {
            "schema": SCHEMA,
            "operation": "retrieve",
            "status": "blocked",
            "reason": "sessions-unavailable",
            "vault": str(vault),
        }
    notes: list[SessionNote] = []
    parse_errors: list[dict[str, str]] = []
    for path in sorted(session_dir.glob("*.md")):
        if not SESSION_NAME.fullmatch(path.name):
            continue
        try:
            notes.append(_read_frontmatter(path))
        except (OSError, FrontmatterError) as exc:
            parse_errors.append(
                {"ref": f"vault:AI/Sessions/{path.name}", "error": str(exc)}
            )
    inbound = _supersession_map(notes)
    known_refs = {note.ref for note in notes}
    ranked, direct_matches = _ranked_projection(notes, terms, inbound)
    active_ranked = [item for item in ranked if item[1].ref not in inbound]
    superseded_ranked = [item for item in ranked if item[1].ref in inbound]
    content_used = 0
    omitted_by_budget = 0
    active: list[dict[str, Any]] = []
    for _, note, match_route in active_ranked[:max_results]:
        item, used = _result_item(
            note,
            match_route=match_route,
            inbound=inbound,
            vault=vault,
            repo_roots=repo_roots,
            known_refs=known_refs,
            today=today or dt.date.today(),
            stale_days=stale_days,
            remaining_bytes=max(0, max_bytes - content_used),
        )
        if item is None:
            omitted_by_budget += 1
            continue
        active.append(item)
        content_used += used
    excluded: list[dict[str, Any]] = []
    for _, note, match_route in superseded_ranked[:max_results]:
        item, used = _result_item(
            note,
            match_route=match_route,
            inbound=inbound,
            vault=vault,
            repo_roots=repo_roots,
            known_refs=known_refs,
            today=today or dt.date.today(),
            stale_days=stale_days,
            remaining_bytes=max(0, max_bytes - content_used),
        )
        if item is None:
            omitted_by_budget += 1
            continue
        excluded.append(item)
        content_used += used
    return {
        "schema": SCHEMA,
        "operation": "retrieve",
        "status": "ok",
        "vault": str(vault),
        "query": query,
        "limits": {
            "max_results": max_results,
            "max_content_bytes": max_bytes,
            "returned_content_bytes": content_used,
            "content_scope": "sum of compact UTF-8 JSON answer objects, including metadata",
            "omitted_by_content_budget": omitted_by_budget,
            "stale_days": stale_days,
        },
        "index": _index_status(
            vault, notes, actual_count=len(notes) + len(parse_errors)
        ),
        "current_state": _current_state_status(vault),
        "corpus": {
            "session_files": len(notes) + len(parse_errors),
            "parsed": len(notes),
            "yaml_errors": len(parse_errors),
            "errors": parse_errors[:20],
            "errors_truncated": max(0, len(parse_errors) - 20),
        },
        "matches": direct_matches,
        "projected_matches": len(ranked),
        "active_answers": active,
        "excluded_superseded": excluded,
    }


def _benchmark_note(
    *,
    day: dt.date,
    slug: str,
    topic: str,
    summary: str,
    provenance: list[str],
    supersedes: list[str] | None = None,
    reused_refs: list[str] | None = None,
    reuse_effect: str | None = None,
) -> tuple[str, str]:
    name = f"{day.isoformat()}-1200-codex-{slug}.md"
    frontmatter: dict[str, Any] = {
        "type": "ai-session",
        "session_contract": 3,
        "date": day,
        "occurred_at": f"{day.isoformat()}T12:00:00+00:00",
        "recorded_at": f"{day.isoformat()}T12:00:00+00:00",
        "tool": "codex",
        "capture": "manual",
        "topic": topic,
        "outcome": "done",
        "record_type": "verification",
        "delivery_state": "verified",
        "semantic_summary": summary,
        "retrieval": topic.split(),
        "artifacts": [],
        "source_refs": [],
        "provenance_refs": provenance,
        "canonical_files": [],
        "decision_ids": [],
    }
    if supersedes:
        frontmatter["supersedes"] = supersedes
    if reused_refs is not None:
        frontmatter["reused_refs"] = reused_refs
    if reuse_effect is not None:
        frontmatter["reuse_effect"] = reuse_effect
    text = (
        "---\n"
        + yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
        + "---\n\n"
    )
    text += "## Cel\nBenchmark.\n\n## Co ustalono\n- Kontrola.\n\n"
    text += "## Stan wykonania i provenance\n\n| Rola | Ref | Stan | Co |\n|---|---|---|---|\n| verify | fixture | verified | benchmark |\n\n"
    text += "## Routing pamięci\n\n| Element | Typ | Miejsce | Akcja |\n|---|---|---|---|\n| benchmark | fakt | session-only | zachowano |\n"
    return name, text


def run_benchmark() -> dict[str, Any]:
    today = dt.date.today()
    old_day = today - dt.timedelta(days=90)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        repo = root / "repo"
        vault = root / "vault"
        sessions = vault / "AI" / "Sessions"
        sessions.mkdir(parents=True)
        (vault / "AI" / "Current-State.md").write_text(
            "---\nupdated: 2026-09-10\nsnapshot_date: 2026-08-02\n---\n",
            encoding="utf-8",
        )
        repo.mkdir()
        _git(repo, "init", "-q")
        _git(repo, "config", "user.email", "benchmark@example.invalid")
        _git(repo, "config", "user.name", "Brain Memory Benchmark")
        (repo / "docs").mkdir()
        (repo / "docs" / "report.md").write_text("# Evidence\n", encoding="utf-8")
        _git(repo, "add", "docs/report.md")
        committed = _git(repo, "commit", "-qm", "benchmark evidence")
        if committed.returncode != 0:
            return {
                "schema": SCHEMA,
                "operation": "benchmark",
                "status": "blocked",
                "reason": committed.stderr.strip() or "git commit failed",
            }
        commit = _git(repo, "rev-parse", "HEAD").stdout.strip()
        evidence = f"verify:repo:fixture@{commit}:docs/report.md"
        old_name, old_text = _benchmark_note(
            day=old_day,
            slug="old-answer",
            topic="deployment answer",
            summary="stale deployment answer",
            provenance=[evidence],
        )
        old_ref = f"vault:AI/Sessions/{old_name}"
        current_name, current_text = _benchmark_note(
            day=today,
            slug="current-answer",
            topic="corrected rollout truth",
            summary="current corrected rollout truth",
            provenance=[evidence],
            supersedes=[old_ref.removeprefix("vault:")],
        )
        current_ref = f"vault:AI/Sessions/{current_name}"
        unresolved_name, unresolved_text = _benchmark_note(
            day=today,
            slug="unsupported",
            topic="unsupported receipt",
            summary="unsupported receipt without available repository",
            provenance=[f"report:repo:missing@{commit}:docs/report.md"],
        )
        reuse_name, reuse_text = _benchmark_note(
            day=today,
            slug="reuse",
            topic="reuse release gate",
            summary="reuse release gate answer",
            provenance=[evidence],
            reused_refs=[current_ref],
            reuse_effect="Avoided repeating the superseded deployment choice.",
        )
        for name, text in (
            (old_name, old_text),
            (current_name, current_text),
            (unresolved_name, unresolved_text),
            (reuse_name, reuse_text),
        ):
            (sessions / name).write_text(text, encoding="utf-8")
        (sessions / "__manifest.md").write_text(
            "---\nsession_contract: 3\nsession_contract_cutover: 2020-01-01-0000\n---\n",
            encoding="utf-8",
        )
        (sessions / "__index.md").write_text(
            "---\nkind: session-index\nnotes: 1\ngenerated: 2020-01-01\n---\n",
            encoding="utf-8",
        )
        current = retrieve(
            vault, "deployment answer", repo_roots={"fixture": repo}, today=today
        )
        unresolved = retrieve(
            vault, "unsupported receipt", repo_roots={"fixture": repo}, today=today
        )
        reuse = retrieve(
            vault, "reuse release gate", repo_roots={"fixture": repo}, today=today
        )
        measures = {
            "fresh_current_selected": [
                item["ref"] for item in current["active_answers"]
            ]
            == [current_ref],
            "current_reached_by_reverse_supersession": current["active_answers"][0][
                "match_route"
            ]
            == "supersession",
            "superseded_excluded": [
                item["ref"] for item in current["excluded_superseded"]
            ]
            == [old_ref],
            "unresolved_labeled": unresolved["active_answers"][0]["answer_status"]
            == "current-unresolved",
            "reuse_evidence_backed": reuse["active_answers"][0]["reuse"]["state"]
            == "evidence-backed",
            "stale_index_visible": current["index"]["state"] == "stale",
        }
        return {
            "schema": SCHEMA,
            "operation": "benchmark",
            "status": "ok" if all(measures.values()) else "failed",
            "temporary_inputs_removed_on_exit": True,
            "queries": {
                "deployment answer": current,
                "unsupported receipt": unresolved,
                "reuse release gate": reuse,
            },
            "measures": measures,
        }


def _repo_roots(values: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    for value in values:
        if "=" not in value:
            raise argparse.ArgumentTypeError("--repo-root requires NAME=/absolute/path")
        name, raw_path = value.split("=", 1)
        if not name or SAFE_REPO_NAME.fullmatch(name) is None:
            raise argparse.ArgumentTypeError(f"unsafe repository name: {name!r}")
        path = Path(raw_path)
        if not path.is_absolute():
            raise argparse.ArgumentTypeError("--repo-root path must be absolute")
        result[name] = path
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser(
        "validate", help="validate session YAML and provenance"
    )
    validate.add_argument("--vault", type=Path, required=True)
    selection = validate.add_mutually_exclusive_group()
    selection.add_argument("--since")
    selection.add_argument("--note", help="validate this exact session basename only")
    validate.add_argument("--repo-root", action="append", default=[])
    validate.add_argument("--format", choices=("json", "doctor"), default="json")
    retrieve_parser = commands.add_parser(
        "retrieve", help="return a bounded current projection"
    )
    retrieve_parser.add_argument("--vault", type=Path, required=True)
    retrieve_parser.add_argument("--query", required=True)
    retrieve_parser.add_argument("--max-results", type=int, default=5)
    retrieve_parser.add_argument("--max-bytes", type=int, default=12_000)
    retrieve_parser.add_argument("--stale-days", type=int, default=45)
    retrieve_parser.add_argument("--repo-root", action="append", default=[])
    refresh = commands.add_parser(
        "refresh-index", help="rebuild the derived session index"
    )
    refresh.add_argument("--vault", type=Path, required=True)
    refresh.add_argument("--if-stale", action="store_true")
    refresh.add_argument("--lag-threshold", type=int, default=25)
    refresh.add_argument("--recent-limit", type=int, default=25)
    refresh.add_argument("--json", action="store_true")
    refresh.add_argument("--dry-run", action="store_true")
    commands.add_parser("benchmark", help="run the fixed temporary-receipt benchmark")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        roots = _repo_roots(getattr(args, "repo_root", []))
    except argparse.ArgumentTypeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.command == "validate":
        if args.since is not None and CUTOVER.fullmatch(args.since) is None:
            print("error: --since must use YYYY-MM-DD-HHMM", file=sys.stderr)
            return 2
        result = validate_vault(
            args.vault, since=args.since, note_name=args.note, repo_roots=roots
        )
        if args.format == "doctor":
            print("\n".join(doctor_lines(result)))
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return 1 if result["status"] in {"invalid", "blocked"} else 0
    if args.command == "retrieve":
        if not 1 <= args.max_results <= 20:
            print("error: --max-results must be between 1 and 20", file=sys.stderr)
            return 2
        if not 256 <= args.max_bytes <= 65_536:
            print("error: --max-bytes must be between 256 and 65536", file=sys.stderr)
            return 2
        if not 1 <= args.stale_days <= 3650:
            print("error: --stale-days must be between 1 and 3650", file=sys.stderr)
            return 2
        result = retrieve(
            args.vault,
            args.query,
            max_results=args.max_results,
            max_bytes=args.max_bytes,
            stale_days=args.stale_days,
            repo_roots=roots,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        return 0 if result["status"] == "ok" else 1
    if args.command == "refresh-index":
        if args.lag_threshold < 0 or args.recent_limit < 0:
            print("error: index limits must be nonnegative", file=sys.stderr)
            return 2
        try:
            result = refresh_index(
                args.vault,
                if_stale=args.if_stale,
                lag_threshold=args.lag_threshold,
                recent_limit=args.recent_limit,
                dry_run=args.dry_run,
            )
        except OSError as exc:
            print(f"FAIL index: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        else:
            print(
                f"Index: {result['status']}; notes: {result['notes']}; lag: {result['lag']}; malformed: {result['malformed_count']}"
            )
            for name, error in result["malformed"].items():
                print(f"WARN malformed note {name}: {error}")
        return 0
    result = run_benchmark()
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
