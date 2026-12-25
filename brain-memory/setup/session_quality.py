#!/usr/bin/env python3
"""Validation of brain-memory session notes."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import yaml


SCHEMA = "brain-memory-session-quality-v1"
SUPPORTED_CONTRACTS = {3, 4}
SESSION_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}-.+\.md$")
CUTOVER = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{4}$")
NAMED_UNMATCHED_FILES = 5
LOCAL_REPO_REF = re.compile(
    r"^(?P<role>plan|report|change|verify):repo:"
    r"(?P<repo>[^@:\s]+)@(?P<revision>[^:\s]+)"
    r"(?::(?P<path>[^#]*))?(?:#(?P<fragment>.*))?$"
)
INVALID_REF_STATUSES = {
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
CONTRACT4_FIELDS: dict[str, str] = {
    **{
        field: BASE_FIELDS[field]
        for field in ("type", "session_contract", "occurred_at", "topic", "outcome")
    },
    "tool": BASE_FIELDS["tool"] + "|antigravity",
    "delivery_state": CONTRACT3_FIELDS["delivery_state"],
    "semantic_summary": CONTRACT3_FIELDS["semantic_summary"],
    "retrieval": "list of at least 3 strings",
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


def _is_stamp(value: str) -> bool:
    if CUTOVER.fullmatch(value) is None:
        return False
    try:
        dt.datetime.strptime(value, "%Y-%m-%d-%H%M")
    except ValueError:
        return False
    return True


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
        tools = ("claude", "codex", "chatgpt-work", "openclaw")
        return value in tools or (contract == 4 and value == "antigravity")
    if name == "capture":
        return value in {"manual", "imported"}
    if name == "outcome":
        return value in ("done", "partial", "abandoned")
    if name == "record_type":
        return isinstance(value, str) and value in ALLOWED_STATES
    if name == "delivery_state":
        return isinstance(value, str) and any(
            value in states for states in ALLOWED_STATES.values()
        )
    if name in {"topic", "semantic_summary"}:
        return isinstance(value, str) and bool(value.strip())
    if name == "retrieval" and contract == 4:
        return isinstance(value, list) and len(value) >= 3 and _string_list(value)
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


def _section_has_text(body: str, heading: str) -> bool:
    inside = False
    for line in body.splitlines():
        if line.startswith("## "):
            inside = line.rstrip() == heading
        elif inside and re.search(r"\w", line):
            return True
    return False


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
    verified = sum(bool(item["verified"]) for item in refs)
    if any(item["status"] in INVALID_REF_STATUSES for item in refs):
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


def _shape_failures(
    note: SessionNote, contract: int, fields: dict[str, str], headings: tuple[str, ...]
) -> list[dict[str, str]]:
    name = note.path.name
    return [
        _issue(
            "fail",
            "invalid-field",
            f"brak lub niepoprawne pole {field} (oczekiwano {expected})",
            note=name,
        )
        for field, expected in fields.items()
        if not _valid_field(field, note.frontmatter.get(field), contract)
    ] + [
        _issue("fail", "missing-section", f"brak {heading}", note=name)
        for heading in headings
        if not _has_heading(note.body, heading)
    ]


def _content_warnings(note: SessionNote, rules_home: str) -> list[dict[str, str]]:
    name = note.path.name
    issues: list[dict[str, str]] = []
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
        and rules_home not in note.body
    ):
        issues.append(
            _issue(
                "warn",
                "unrouted-preference",
                f"wygląda na preferencję/korektę bez śladu routingu do {rules_home}",
                note=name,
            )
        )
    return issues


def _validate_note4(
    note: SessionNote, vault: Path, repo_roots: dict[str, Path], *, single_note: bool
) -> list[dict[str, str]]:
    evidence = "## Dowody i źródła"
    issues = _shape_failures(
        note,
        4,
        CONTRACT4_FIELDS,
        ("## Cel", "## Co ustalono", evidence),
    )
    if _has_heading(note.body, evidence) and not _section_has_text(note.body, evidence):
        issues.append(
            _issue(
                "fail",
                "empty-evidence",
                f"{evidence} jest puste; podaj dowód albo napisz, dlaczego go nie ma",
                note=note.path.name,
            )
        )
    # A file or a commit may legitimately disappear after the note is written.
    severity = "fail" if single_note else "warn"
    for field in ("artifacts", "supersedes"):
        value = note.frontmatter.get(field)
        for ref in value if isinstance(value, list) else [value]:
            if not isinstance(ref, str):
                continue
            target = _resolve_vault_ref(ref, vault)
            if target is not None:
                if target["verified"] or (
                    "path" in target and (vault / target["path"]).is_dir()
                ):
                    continue
                code, message = "missing-vault-path", f"nie ma pliku {ref}"
            else:
                # Format 4 writes no role; `change` accepts a file, a directory or
                # a bare commit.
                status = _resolve_repo_ref(
                    f"change:{ref}" if ref.startswith("repo:") else ref, repo_roots
                )["status"]
                if status not in INVALID_REF_STATUSES:
                    continue
                code = "invalid-repo-ref"
                message = f"nie znaleziono commita albo pliku ({status}): {ref}"
            issues.append(
                _issue(severity, code, f"{field}: {message}", note=note.path.name)
            )
    return issues + _content_warnings(note, "AI/Rules/")


def _validate_note3(
    note: SessionNote,
    vault: Path,
    repo_roots: dict[str, Path],
    known_refs: set[str],
) -> tuple[list[dict[str, str]], dict[str, Any]]:
    name = note.path.name
    issues = _shape_failures(
        note,
        3,
        {**BASE_FIELDS, **CONTRACT3_FIELDS},
        ("## Cel", "## Co ustalono", "## Routing pamięci"),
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
    issues.extend(_content_warnings(note, "AI/Working-Agreement"))
    provenance = resolve_provenance(note, vault, repo_roots)
    issues.extend(
        _issue(
            "fail",
            "invalid-provenance",
            f"provenance {result['status']}: {result['ref']}",
            note=name,
        )
        for result in provenance["refs"]
        if result["status"] in INVALID_REF_STATUSES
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
        raw_cutover if isinstance(raw_cutover, str) and _is_stamp(raw_cutover) else None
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
        checked = contract
        declared = note.frontmatter.get("session_contract")
        if window is not None and stamp < window:
            # Only --note reaches an older note: its own header names its format.
            if not isinstance(declared, int) or declared not in SUPPORTED_CONTRACTS:
                issues.append(
                    _issue(
                        "warn",
                        "contract-unchecked",
                        f"starszy wpis deklaruje session_contract: {declared}, którego ten linter nie sprawdza",
                        note=path.name,
                    )
                )
                continue
            checked = declared
        elif declared != contract:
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
        current += checked == contract
        if checked == 4:
            issues.extend(
                _validate_note4(
                    note, vault, repo_roots, single_note=note_name is not None
                )
            )
            continue
        note_issues, detail = _validate_note3(note, vault, repo_roots, known_refs)
        issues.extend(note_issues)
        provenance_counts[detail["provenance"]["state"]] += 1
        report["notes"].append(detail)
    unmatched = sorted(
        path.name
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
        named = ", ".join(unmatched[:NAMED_UNMATCHED_FILES])
        if len(unmatched) > NAMED_UNMATCHED_FILES:
            named += f" i {len(unmatched) - NAMED_UNMATCHED_FILES} więcej"
        issues.append(
            _issue(
                "warn",
                "unmatched-files",
                f"pominięto {len(unmatched)} plik(ów) *.md niepasujących do wzorca nazwy sesji (bez __manifest.md): {named}",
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
        "unmatched": len(unmatched),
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
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        roots = _repo_roots(args.repo_root)
    except argparse.ArgumentTypeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.since is not None and not _is_stamp(args.since):
        print("error: --since must be a valid YYYY-MM-DD-HHMM", file=sys.stderr)
        return 2
    result = validate_vault(
        args.vault, since=args.since, note_name=args.note, repo_roots=roots
    )
    if args.format == "doctor":
        print("\n".join(doctor_lines(result)))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 1 if result["status"] in {"invalid", "blocked"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
