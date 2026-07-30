#!/usr/bin/env python3
"""Persist one validated terminal-continuation pointer in a local vault.

The writer deliberately accepts only the complete object returned by
``prepare_terminal_continuation``.  It re-derives that object from its facts
before touching the vault, so a caller cannot turn a handoff into an arbitrary
file write.  It has no network, subprocess, MCP, or stdin dependency.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import re
import secrets
import stat
import sys
import time
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

import terminal_continuation as router


WRITER_NAME: Final = "record-terminal-continuation.py"
CONTRACT_VERSION: Final = router.CONTRACT_VERSION
LEGACY_CONTRACT_VERSION: Final = 1
MAX_CONFIG_BYTES: Final = 16 * 1024
MAX_REQUEST_BYTES: Final = 64 * 1024
MAX_RECORD_BYTES: Final = 64 * 1024
MAX_CONTINUATIONS: Final = 4_096
_FILENAME_STAMP = re.compile(r"^\d{8}-\d{6}Z$")
_CONTINUATION_ID = re.compile(r"^tc_[a-f0-9]{20}$")
_SKILL = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{1,127}$")
_CONTINUATION_FILENAME = re.compile(
    r"^(?P<stamp>\d{8}-\d{6}Z)-record-terminal-continuation-"
    r"(?P<skill>[A-Za-z][A-Za-z0-9_.-]{1,127})-"
    r"(?P<continuation_id>tc_[a-f0-9]{20})\.md$"
)
_FRONTMATTER_LINE = re.compile(r"^(?P<key>[a-z_]+): (?P<value>.*)$")
_RECORD_FRONTMATTER_FIELDS: Final = frozenset(
    {
        "continuation_contract",
        "type",
        "writer",
        "continuation_id",
        "terminal_key",
        "occurred_at",
        "skill",
        "terminal_outcome",
        "terminal_state",
        "handoff_digest",
        "memory_write",
        "handoff_delivery",
        "portable_reference",
        "primary_action",
        "proactive_action",
        "review_trigger",
        "source_refs",
        "output_refs",
        "guide_ref",
        "findings_ref",
        "graph_frontier",
        "graph_ref_set",
    }
)
_LEGACY_RECORD_FRONTMATTER_FIELDS: Final = frozenset(
    _RECORD_FRONTMATTER_FIELDS - {"handoff_digest", "handoff_delivery"}
)
_RECORD_SECTIONS: Final = (
    "# Kontynuacja terminalna",
    "## Stan i granica",
    "## Handoff następnej sesji",
    "## Routing pamięci",
)


@dataclass(frozen=True)
class WriterError(Exception):
    """A stable machine-readable failure that leaves no new pointer behind."""

    memory_write: str
    code: str
    reason: str
    unblock: str


@dataclass(frozen=True)
class VaultLayout:
    """Validated local vault directories, held open to avoid symlink escapes."""

    root: Path
    ai: Path
    root_fd: int
    ai_fd: int

    def close(self) -> None:
        os.close(self.ai_fd)
        os.close(self.root_fd)


def _canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _result_line(value: dict[str, object]) -> None:
    """The CLI has exactly one stdout protocol: one compact JSON object."""

    sys.stdout.write(_canonical_json(value) + "\n")


def _generic_handoff() -> str:
    return (
        "Kontynuuj wyłącznie na podstawie zweryfikowanych faktów terminalnych. "
        "Lokalny zapis kontynuacji nie został wykonany; napraw wskazany warunek, "
        "ponownie przygotuj ten sam ograniczony zestaw danych i nie zmieniaj grafu "
        "ani zapieczętowanych artefaktów podczas odzyskiwania pamięci."
    )


def _no_follow_flags() -> int:
    return getattr(os, "O_NOFOLLOW", 0)


def _directory_flags() -> int:
    return os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | _no_follow_flags()


def _read_fd_limited(fd: int, maximum: int) -> bytes:
    chunks: list[bytes] = []
    remaining = maximum + 1
    while remaining:
        chunk = os.read(fd, min(64 * 1024, remaining))
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    content = b"".join(chunks)
    if len(content) > maximum:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Dane wejściowe przekraczają dozwolony limit.",
            "Przygotuj ponownie zwarty zestaw danych przez lokalny moduł trasujący.",
        )
    return content


def _read_regular_path(path: Path, maximum: int, *, error: WriterError) -> bytes:
    try:
        before = os.lstat(path)
    except FileNotFoundError as exc:
        raise error from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise error
    try:
        fd = os.open(path, os.O_RDONLY | _no_follow_flags())
    except OSError as exc:
        raise error from exc
    try:
        after = os.fstat(fd)
        if not stat.S_ISREG(after.st_mode):
            raise error
        return _read_fd_limited(fd, maximum)
    finally:
        os.close(fd)


def _read_regular_at(
    directory_fd: int, name: str, maximum: int, *, error: WriterError
) -> bytes:
    try:
        before = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
    except FileNotFoundError as exc:
        raise error from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise error
    try:
        fd = os.open(name, os.O_RDONLY | _no_follow_flags(), dir_fd=directory_fd)
    except OSError as exc:
        raise error from exc
    try:
        after = os.fstat(fd)
        if not stat.S_ISREG(after.st_mode):
            raise error
        return _read_fd_limited(fd, maximum)
    finally:
        os.close(fd)


def _safe_prepared_candidate(path: Path) -> dict[str, Any] | None:
    """Retain a verified prepared payload when the vault is unavailable.

    The candidate never grants UI-delivery authority: it only lets a local
    failure echo the exact handoff, continuation ID, and handoff digest the
    router already bound. Full equivalence is checked again before any
    directory or record is created.
    """

    try:
        raw = _read_regular_path(
            path,
            MAX_REQUEST_BYTES,
            error=WriterError("blocked", "REQUEST_PATH_INVALID", "", ""),
        )
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, WriterError):
        return None
    if not isinstance(value, dict) or set(value) != {
        "contract",
        "continuation_id",
        "terminal_key",
        "filename_stamp",
        "filename_key",
        "handoff",
        "handoff_digest",
        "memory_write",
        "handoff_delivery",
        "facts",
        "routing",
        "record",
    }:
        return None
    try:
        expected = router.prepare_terminal_continuation(value["facts"])
    except Exception:
        return None
    if _canonical_json(value) != _canonical_json(expected):
        return None
    return expected


def _parse_request_path(argv: list[str]) -> Path:
    if len(argv) != 2 or argv[0] != "--request":
        raise WriterError(
            "blocked",
            "REQUEST_PATH_INVALID",
            "Writer wymaga dokładnie --request z absolutną ścieżką JSON.",
            "Przekaż istniejący plik JSON przez --request /absolutna/sciezka.json.",
        )
    raw = argv[1]
    if not raw or not os.path.isabs(raw) or os.path.normpath(raw) != raw:
        raise WriterError(
            "blocked",
            "REQUEST_PATH_INVALID",
            "Ścieżka żądania musi być bezwzględna i bez segmentów nawigacyjnych.",
            "Przekaż kanoniczną absolutną ścieżkę pliku JSON.",
        )
    return Path(raw)


def _config_path() -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg is not None:
        if not xdg or not os.path.isabs(xdg) or os.path.normpath(xdg) != xdg:
            raise WriterError(
                "unavailable",
                "CONFIG_INVALID",
                "XDG_CONFIG_HOME nie wskazuje poprawnej absolutnej lokalizacji.",
                "Napraw lokalne XDG_CONFIG_HOME albo uruchom setup Brain Memory.",
            )
        return Path(xdg) / "brain-memory" / "config.json"
    home = os.environ.get("HOME")
    if not home or not os.path.isabs(home) or os.path.normpath(home) != home:
        raise WriterError(
            "unavailable",
            "CONFIG_INVALID",
            "HOME nie wskazuje poprawnej absolutnej lokalizacji konfiguracji.",
            "Ustaw prawidłowe HOME albo uruchom setup Brain Memory.",
        )
    return Path(home) / ".config" / "brain-memory" / "config.json"


def _load_config() -> dict[str, object]:
    path = _config_path()
    missing = WriterError(
        "unavailable",
        "CONFIG_MISSING",
        "Brak lokalnego config.json Brain Memory.",
        "Uruchom brain-memory/setup/setup.sh dla tego lokalnego vaultu.",
    )
    raw = _read_regular_path(path, MAX_CONFIG_BYTES, error=missing)
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WriterError(
            "unavailable",
            "CONFIG_INVALID",
            "Lokalny config.json Brain Memory nie jest poprawnym JSON-em.",
            "Napraw config.json przez bezpieczny setup Brain Memory.",
        ) from exc
    if not isinstance(value, dict):
        raise WriterError(
            "unavailable",
            "CONFIG_INVALID",
            "Lokalny config.json musi być obiektem zgodnym z kontraktem bootstrapu.",
            "Uruchom ponownie konfigurację Brain Memory na tym komputerze.",
        )
    installed = value.get("installed_agents")
    if (
        value.get("schema_version") != 1
        or not isinstance(value.get("vault_root"), str)
        or not isinstance(installed, list)
        or not all(agent in {"codex", "claude"} for agent in installed)
        or not isinstance(value.get("mcp_configured"), bool)
    ):
        raise WriterError(
            "unavailable",
            "CONFIG_INVALID",
            "Lokalny config.json nie spełnia kontraktu Brain Memory v1.",
            "Uruchom ponownie konfigurację Brain Memory na tym komputerze.",
        )
    return value


def _open_checked_directory(
    path: Path, *, missing: WriterError, invalid: WriterError
) -> int:
    try:
        before = os.lstat(path)
    except FileNotFoundError as exc:
        raise missing from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISDIR(before.st_mode):
        raise invalid
    try:
        fd = os.open(path, _directory_flags())
    except OSError as exc:
        raise invalid from exc
    if not stat.S_ISDIR(os.fstat(fd).st_mode):
        os.close(fd)
        raise invalid
    return fd


def _open_checked_child_directory(
    parent_fd: int, name: str, *, missing: WriterError, invalid: WriterError
) -> int:
    try:
        before = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
    except FileNotFoundError as exc:
        raise missing from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISDIR(before.st_mode):
        raise invalid
    try:
        fd = os.open(name, _directory_flags(), dir_fd=parent_fd)
    except OSError as exc:
        raise invalid from exc
    if not stat.S_ISDIR(os.fstat(fd).st_mode):
        os.close(fd)
        raise invalid
    return fd


def _validate_vault(config: dict[str, object]) -> VaultLayout:
    root_raw = config["vault_root"]
    assert isinstance(root_raw, str)
    if not os.path.isabs(root_raw):
        raise WriterError(
            "blocked",
            "VAULT_ROOT_NOT_ABSOLUTE",
            "vault_root nie jest ścieżką absolutną.",
            "Uruchom setup Brain Memory z lokalną absolutną ścieżką vaultu.",
        )
    if os.path.normpath(root_raw) != root_raw or os.path.realpath(root_raw) != root_raw:
        raise WriterError(
            "blocked",
            "VAULT_ROOT_NOT_CANONICAL",
            "vault_root nie jest kanoniczną ścieżką bez dowiązań symbolicznych.",
            "Uruchom setup Brain Memory ponownie dla kanonicznej lokalizacji vaultu.",
        )
    root = Path(root_raw)
    root_fd = _open_checked_directory(
        root,
        missing=WriterError(
            "unavailable",
            "VAULT_MISSING",
            "Skonfigurowany vault_root nie istnieje lokalnie.",
            "Przywróć lokalny vault albo uruchom setup z właściwą ścieżką.",
        ),
        invalid=WriterError(
            "unavailable",
            "VAULT_NOT_DIRECTORY",
            "Skonfigurowany vault_root nie jest zwykłym katalogiem.",
            "Wskaż rzeczywisty katalog vaultu przez setup Brain Memory.",
        ),
    )
    ai = root / "AI"
    try:
        ai_fd = _open_checked_child_directory(
            root_fd,
            "AI",
            missing=WriterError(
                "unavailable",
                "AI_ROOT_MISSING",
                "W skonfigurowanym vaulcie brakuje katalogu AI/.",
                "Przywróć prawidłowy lokalny vault z AI/.",
            ),
            invalid=WriterError(
                "blocked",
                "AI_PATH_ESCAPE",
                "AI/ nie jest bezpiecznym zwykłym katalogiem wewnątrz vaultu.",
                "Usuń niebezpieczne dowiązanie i przywróć lokalny katalog AI/.",
            ),
        )
    except Exception:
        os.close(root_fd)
        raise
    manifest_error = WriterError(
        "unavailable",
        "AI_MANIFEST_MISSING",
        "W lokalnym AI/ brakuje bezpiecznego __manifest.md.",
        "Przywróć AI/__manifest.md z lokalnego vaultu przed zapisem kontynuacji.",
    )
    try:
        _read_regular_at(ai_fd, "__manifest.md", MAX_CONFIG_BYTES, error=manifest_error)
    except Exception:
        os.close(ai_fd)
        os.close(root_fd)
        raise
    mode = os.fstat(ai_fd).st_mode
    if not (mode & 0o222) or not os.access(ai, os.W_OK | os.X_OK):
        os.close(ai_fd)
        os.close(root_fd)
        raise WriterError(
            "blocked",
            "AI_NOT_WRITABLE",
            "Zweryfikowany katalog AI/ nie jest zapisywalny przez bieżącego użytkownika.",
            "Nadaj lokalnemu użytkownikowi zapis do AI/ albo napraw uprawnienia vaultu.",
        )
    return VaultLayout(root=root, ai=ai, root_fd=root_fd, ai_fd=ai_fd)


def _prepare_request(path: Path) -> dict[str, Any]:
    raw = _read_regular_path(
        path,
        MAX_REQUEST_BYTES,
        error=WriterError(
            "blocked",
            "REQUEST_PATH_INVALID",
            "Plik żądania nie istnieje, nie jest zwykłym plikiem albo jest dowiązaniem.",
            "Przekaż bezpieczny istniejący plik JSON przez --request.",
        ),
    )
    try:
        supplied = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Żądanie kontynuacji nie jest poprawnym JSON-em UTF-8.",
            "Przygotuj nowy zestaw danych bezpośrednio przez lokalny moduł trasujący.",
        ) from exc
    if not isinstance(supplied, dict) or set(supplied) != {
        "contract",
        "continuation_id",
        "terminal_key",
        "filename_stamp",
        "filename_key",
        "handoff",
        "handoff_digest",
        "memory_write",
        "handoff_delivery",
        "facts",
        "routing",
        "record",
    }:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Żądanie musi być dokładnym pełnym wynikiem prepare_terminal_continuation.",
            "Przygotuj ponownie zestaw danych przez aktualny lokalny moduł trasujący.",
        )
    try:
        expected = router.prepare_terminal_continuation(supplied["facts"])
    except Exception as exc:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Fakty terminalne nie przechodzą walidacji wspólnego modułu trasującego.",
            "Napraw fakty terminalne i przygotuj nowy zestaw danych modułu trasującego.",
        ) from exc
    if _canonical_json(supplied) != _canonical_json(expected):
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Żądanie nie odpowiada dokładnie deterministycznemu wynikowi modułu trasującego.",
            "Nie modyfikuj zestawu danych ręcznie; przekaż świeży wynik modułu trasującego.",
        )
    return expected


def _continuation_filename(prepared: dict[str, Any]) -> str:
    stamp = prepared["filename_stamp"]
    continuation_id = prepared["continuation_id"]
    facts = prepared["facts"]
    handoff = prepared.get("handoff")
    handoff_digest = prepared.get("handoff_digest")
    if (
        not isinstance(stamp, str)
        or not _FILENAME_STAMP.fullmatch(stamp)
        or not isinstance(continuation_id, str)
        or not _CONTINUATION_ID.fullmatch(continuation_id)
        or not isinstance(facts, dict)
        or not isinstance(facts.get("invocation"), dict)
        or not isinstance(handoff, str)
        or not isinstance(handoff_digest, str)
        or not router._DIGEST.fullmatch(handoff_digest)
        or handoff_digest != router.handoff_digest(handoff)
        or prepared.get("memory_write") != router.MEMORY_WRITE_PENDING
        or prepared.get("handoff_delivery") != router.HANDOFF_DELIVERY_UNOBSERVED
    ):
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Zestaw danych modułu trasującego ma niepoprawny klucz nazwy kontynuacji.",
            "Przygotuj świeży zestaw danych przez aktualny lokalny moduł trasujący.",
        )
    skill = facts["invocation"].get("skill")
    if not isinstance(skill, str) or not _SKILL.fullmatch(skill):
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Zestaw danych modułu trasującego ma niepoprawną nazwę umiejętności.",
            "Przygotuj świeży zestaw danych przez aktualny lokalny moduł trasujący.",
        )
    expected_key = f"{stamp}-{skill}-{continuation_id}"
    if prepared.get("filename_key") != expected_key:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "`filename_key` nie odpowiada faktom modułu trasującego.",
            "Przygotuj świeży zestaw danych przez aktualny lokalny moduł trasujący.",
        )
    return f"{stamp}-record-terminal-continuation-{skill}-{continuation_id}.md"


def _manifest_bytes() -> bytes:
    return (
        b"---\n"
        + f"continuation_contract: {CONTRACT_VERSION}\n".encode("ascii")
        + b"channel: AI/Continuations\n"
        b"writer: record-terminal-continuation.py\n"
        b"---\n\n"
        b"# AI Continuations\n\n"
        b"Append-only, bounded pointers for completed top-level skill invocations. "
        b"They are advisory, never V3 session notes or graph authority.\n\n"
        b"Each record keeps only structured terminal facts, portable references, "
        b"the digest-bound handoff and independent local-write/delivery results. Do not replace, edit, "
        b"or add report bodies, transcripts, graph events or Bot dispatches here.\n"
    )


def _manifest_is_valid(content: bytes) -> bool:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return False
    lines = text.splitlines()
    return (
        len(content) <= MAX_CONFIG_BYTES
        and len(lines) >= 5
        and lines[0] == "---"
        and any(
            f"continuation_contract: {version}" in lines[:8]
            for version in (LEGACY_CONTRACT_VERSION, CONTRACT_VERSION)
        )
        and "channel: AI/Continuations" in lines[:8]
        and f"writer: {WRITER_NAME}" in lines[:8]
    )


def _fsync_directory(directory_fd: int) -> None:
    try:
        os.fsync(directory_fd)
    except OSError as exc:
        if exc.errno not in {errno.EINVAL, errno.ENOTSUP}:
            raise


def _write_all(fd: int, content: bytes) -> None:
    view = memoryview(content)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError(errno.EIO, "short write")
        view = view[written:]


def _publish_exclusive(directory_fd: int, final_name: str, content: bytes) -> bool:
    """Publish bytes atomically without ever replacing a final record.

    A hard link from a fully fsynced same-directory temporary file gives us an
    atomic ``EEXIST`` result.  ``os.replace`` is intentionally never used: it
    could overwrite a concurrent append-only record.
    """

    temporary_name = f".terminal-continuation-{secrets.token_hex(16)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | _no_follow_flags()
    try:
        fd = os.open(temporary_name, flags, 0o600, dir_fd=directory_fd)
    except OSError as exc:
        raise WriterError(
            "write_failed",
            "WRITE_OPEN_FAILED",
            "Nie można utworzyć prywatnego pliku tymczasowego kontynuacji.",
            "Sprawdź lokalne uprawnienia katalogu AI/Continuations/.",
        ) from exc
    try:
        try:
            _write_all(fd, content)
            os.fsync(fd)
        except OSError as exc:
            raise WriterError(
                "write_failed",
                "WRITE_SYNC_FAILED",
                "Nie udało się trwale zapisać kontynuacji przed publikacją.",
                "Sprawdź lokalny dysk i uprawnienia AI/Continuations/.",
            ) from exc
        finally:
            os.close(fd)
        try:
            os.link(
                temporary_name,
                final_name,
                src_dir_fd=directory_fd,
                dst_dir_fd=directory_fd,
                follow_symlinks=False,
            )
        except FileExistsError:
            return False
        except OSError as exc:
            raise WriterError(
                "write_failed",
                "WRITE_PUBLISH_FAILED",
                "Nie udało się opublikować kontynuacji bez nadpisania istniejącego rekordu.",
                "Sprawdź lokalny system plików AI/Continuations/ i spróbuj ponownie.",
            ) from exc
        # The append-only name is already linked atomically.  A filesystem
        # that cannot fsync its directory must not make us claim that no
        # record exists when it demonstrably does.
        with suppress(OSError):
            _fsync_directory(directory_fd)
    finally:
        try:
            os.unlink(temporary_name, dir_fd=directory_fd)
        except FileNotFoundError:
            pass
        except OSError:
            # The immutable final record is already published.  A stale private
            # staging file does not change its truthfulness and is never a record.
            pass
    return True


def _open_or_create_continuations(layout: VaultLayout) -> tuple[int, bool]:
    missing = WriterError(
        "blocked",
        "CONTINUATIONS_MISSING",
        "AI/Continuations/ nie istnieje jeszcze.",
        "Writer może go utworzyć dopiero pod zweryfikowanym AI/.",
    )
    invalid = WriterError(
        "blocked",
        "CONTINUATIONS_PATH_INVALID",
        "AI/Continuations/ nie jest bezpiecznym zwykłym katalogiem.",
        "Przywróć lokalny katalog AI/Continuations/ bez dowiązań symbolicznych.",
    )
    try:
        return (
            _open_checked_child_directory(
                layout.ai_fd, "Continuations", missing=missing, invalid=invalid
            ),
            False,
        )
    except WriterError as exc:
        if exc.code != "CONTINUATIONS_MISSING":
            raise
    try:
        os.mkdir("Continuations", 0o700, dir_fd=layout.ai_fd)
    except FileExistsError:
        return (
            _open_checked_child_directory(
                layout.ai_fd, "Continuations", missing=missing, invalid=invalid
            ),
            False,
        )
    except OSError as exc:
        raise WriterError(
            "write_failed",
            "WRITE_OPEN_FAILED",
            "Nie można utworzyć AI/Continuations/ pod zweryfikowanym AI/.",
            "Sprawdź lokalne uprawnienia katalogu AI/.",
        ) from exc
    return (
        _open_checked_child_directory(
            layout.ai_fd, "Continuations", missing=missing, invalid=invalid
        ),
        True,
    )


def _ensure_manifest(continuations_fd: int, *, create_if_missing: bool) -> None:
    missing = WriterError(
        "blocked",
        "CONTINUATION_MANIFEST_MISSING",
        "AI/Continuations/ istnieje bez własnego manifestu kontraktu.",
        "Przywróć prawidłowy manifest AI/Continuations/__manifest.md.",
    )
    stat_result: os.stat_result | None = None
    for retry in range(11):
        try:
            stat_result = os.stat(
                "__manifest.md", dir_fd=continuations_fd, follow_symlinks=False
            )
            break
        except FileNotFoundError:
            if create_if_missing:
                created = _publish_exclusive(
                    continuations_fd, "__manifest.md", _manifest_bytes()
                )
                if created:
                    content = _manifest_bytes()
                    break
                continue
            if retry == 10:
                raise missing from None
            # A parallel first writer can have created the directory but not
            # yet atomically linked its manifest.  Wait only for that bounded
            # publish window; a durable pre-existing missing manifest remains
            # a refusal rather than being silently repaired.
            time.sleep(0.01)
    else:  # pragma: no cover - loop always breaks or raises.
        raise missing
    if stat_result is not None:
        if stat.S_ISLNK(stat_result.st_mode) or not stat.S_ISREG(stat_result.st_mode):
            raise WriterError(
                "blocked",
                "CONTINUATION_MANIFEST_INVALID",
                "Manifest AI/Continuations/ nie jest zwykłym plikiem bez dowiązań.",
                "Przywróć kompatybilny manifest bez dowiązań symbolicznych.",
            )
        content = _read_regular_at(
            continuations_fd,
            "__manifest.md",
            MAX_CONFIG_BYTES,
            error=WriterError(
                "blocked",
                "CONTINUATION_MANIFEST_INVALID",
                "Manifest AI/Continuations/ nie jest bezpiecznym zwykłym plikiem.",
                "Przywróć kompatybilny manifest bez dowiązań symbolicznych.",
            ),
        )
    if not _manifest_is_valid(content):
        raise WriterError(
            "blocked",
            "CONTINUATION_MANIFEST_INVALID",
            "Manifest AI/Continuations/ nie spełnia kontraktu continuation v1/v2.",
            "Przywróć kompatybilny manifest bez edycji istniejących rekordów.",
        )


def _frontmatter_value(value: object) -> str:
    return _canonical_json(value)


def _pointer_references(prepared: dict[str, Any]) -> dict[str, object]:
    facts = prepared["facts"]
    assert isinstance(facts, dict)
    evidence = facts["evidence"]
    assert isinstance(evidence, dict)
    return {
        "source_refs": evidence["source"],
        "output_refs": evidence["output"],
        "guide_ref": evidence.get("guide"),
        "findings_ref": evidence.get("findings"),
        "graph_frontier": evidence.get("graph", {}).get("frontier", [])
        if isinstance(evidence.get("graph"), dict)
        else [],
        "graph_ref_set": evidence.get("graph", {}).get("ref_set", [])
        if isinstance(evidence.get("graph"), dict)
        else [],
    }


def _record_bytes(prepared: dict[str, Any], portable_reference: str) -> bytes:
    facts = prepared["facts"]
    routing = prepared["routing"]
    assert isinstance(facts, dict) and isinstance(routing, dict)
    invocation = facts["invocation"]
    terminal = facts["terminal"]
    boundary = facts["boundary"]
    assert isinstance(invocation, dict)
    assert isinstance(terminal, dict)
    assert isinstance(boundary, dict)
    primary = routing["primary"]
    proactive = routing["proactive"]
    assert isinstance(primary, dict) and isinstance(proactive, dict)
    references = _pointer_references(prepared)
    lines = [
        "---",
        f"continuation_contract: {CONTRACT_VERSION}",
        "type: terminal-continuation",
        f"writer: {WRITER_NAME}",
        f"continuation_id: {prepared['continuation_id']}",
        f"terminal_key: {prepared['terminal_key']}",
        f"occurred_at: {prepared['facts']['invocation']['occurred_at']}",
        f"skill: {invocation['skill']}",
        f"terminal_outcome: {terminal['outcome']}",
        f"terminal_state: {terminal['state']}",
        f"handoff_digest: {prepared['handoff_digest']}",
        "memory_write: available",
        f"handoff_delivery: {router.HANDOFF_DELIVERY_HOST_REQUIRED}",
        f"portable_reference: {portable_reference}",
        f"primary_action: {primary['branch']}",
        f"proactive_action: {proactive['branch']}",
        f"review_trigger: {_frontmatter_value(proactive['not_before'])}",
        f"source_refs: {_frontmatter_value(references['source_refs'])}",
        f"output_refs: {_frontmatter_value(references['output_refs'])}",
        f"guide_ref: {_frontmatter_value(references['guide_ref'])}",
        f"findings_ref: {_frontmatter_value(references['findings_ref'])}",
        f"graph_frontier: {_frontmatter_value(references['graph_frontier'])}",
        f"graph_ref_set: {_frontmatter_value(references['graph_ref_set'])}",
        "---",
        "",
        "# Kontynuacja terminalna",
        "",
        "## Stan i granica",
        "",
        f"- Stan terminalny: `{terminal['outcome']}` / `{terminal['state']}`.",
        "- Granica: "
        f"praca `{boundary['work']}`, integracja `{boundary['integration']}`, "
        f"dowód `{boundary['evidence']}`, wydanie `{boundary['release']}`.",
        f"- Działanie główne: `{primary['branch']}`; działanie proaktywne: `{proactive['branch']}`.",
        "- Ustrukturyzowane przenośne referencje i fakty routingu są ograniczone "
        "we frontmatterze; rekord celowo nie zawiera treści raportu ani transkrypcji.",
        "",
        "## Handoff następnej sesji",
        "",
        prepared["handoff"],
        "",
        "## Routing pamięci",
        "",
        "- `memory_write`: `available`; `handoff_delivery`: `host_required`; "
        f"`portable_reference`: `{portable_reference}`.",
        "- Lokalny zapis potwierdza tylko pamięć i dokładne bajty pod "
        "`handoff_digest`; nie jest dowodem renderowania handoffu w UI.",
        "- To jest jeden append-only wskaźnik doradczy. Nie jest wpisem sesji V3, "
        "zdarzeniem grafu, kopią raportu, transkrypcją ani dyspozycją dla Bota.",
        "",
    ]
    content = "\n".join(lines).encode("utf-8")
    if len(content) > MAX_RECORD_BYTES:
        raise WriterError(
            "blocked",
            "REQUEST_INVALID",
            "Zwarty rekord kontynuacji przekracza ustalony limit rozmiaru.",
            "Skróć fakty terminalne i przygotuj nowy zestaw danych modułu trasującego.",
        )
    return content


def _record_error(reason: str) -> WriterError:
    return WriterError(
        "blocked",
        "RECORD_INVALID",
        f"Rekord kontynuacji nie spełnia kontraktu v1/v{CONTRACT_VERSION}: {reason}",
        "Wygeneruj nowy rekord przez aktualny writer; nie poprawiaj istniejącego ręcznie.",
    )


def _record_frontmatter(content: bytes) -> tuple[dict[str, str], list[str]]:
    try:
        lines = content.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise _record_error("rekord nie jest UTF-8") from exc
    if not lines or lines[0] != "---":
        raise _record_error("brakuje początkowego frontmatteru")
    fields: dict[str, str] = {}
    closing_index: int | None = None
    for index, line in enumerate(lines[1:], start=1):
        if line == "---":
            closing_index = index
            break
        match = _FRONTMATTER_LINE.fullmatch(line)
        if match is None or match.group("key") in fields:
            raise _record_error("frontmatter ma niepoprawny albo zdublowany wiersz")
        fields[match.group("key")] = match.group("value")
    if closing_index is None:
        raise _record_error("brakuje końca frontmatteru")
    return fields, lines[closing_index + 1 :]


def _record_contract(fields: dict[str, str]) -> int:
    """Accept immutable v1 history and require v2 fields for new records."""

    raw = fields.get("continuation_contract")
    if raw == str(LEGACY_CONTRACT_VERSION):
        expected = _LEGACY_RECORD_FRONTMATTER_FIELDS
    elif raw == str(CONTRACT_VERSION):
        expected = _RECORD_FRONTMATTER_FIELDS
    else:
        raise _record_error("continuation_contract nie jest obsługiwanym v1 ani v2")
    if set(fields) != expected:
        raise _record_error(
            f"frontmatter nie ma dokładnego zestawu pól kontraktu v{raw}"
        )
    return int(raw)


def _record_json_field(fields: dict[str, str], field: str) -> object:
    try:
        return json.loads(fields[field])
    except json.JSONDecodeError as exc:
        raise _record_error(f"{field} nie jest poprawnym JSON-em") from exc


def _validate_record_references(fields: dict[str, str]) -> None:
    try:
        router._require_refs(
            _record_json_field(fields, "source_refs"), "record.source_refs"
        )
        router._require_refs(
            _record_json_field(fields, "output_refs"), "record.output_refs"
        )
        for field in ("guide_ref", "findings_ref"):
            value = _record_json_field(fields, field)
            if value is not None:
                router._require_reference(value, f"record.{field}")
        frontier = router._require_ids(
            _record_json_field(fields, "graph_frontier"), "record.graph_frontier"
        )
        graph_ref_set_raw = _record_json_field(fields, "graph_ref_set")
        state = fields["terminal_state"]
        if state == "graphless":
            if frontier or graph_ref_set_raw != []:
                raise _record_error("rekord w stanie `graphless` zawiera dane grafu")
        else:
            if not frontier:
                raise _record_error("rekord graphowy nie ma graph_frontier")
            if state == "current" and len(frontier) != 1:
                raise _record_error(
                    "stan current wymaga dokładnie jednego graph_frontier"
                )
            if state == "parallel" and len(frontier) < 2:
                raise _record_error(
                    "stan parallel wymaga co najmniej dwóch graph_frontier"
                )
            router._require_ref_set(graph_ref_set_raw, "record.graph_ref_set")
    except router.TerminalContinuationError as exc:
        raise _record_error(f"referencje są niezgodne z routerem ({exc.code})") from exc


def _validate_record_sections(body_lines: list[str]) -> None:
    positions: dict[str, int] = {}
    for section in _RECORD_SECTIONS:
        matches = [index for index, line in enumerate(body_lines) if line == section]
        if len(matches) != 1:
            raise _record_error("wymagane polskie sekcje nie występują dokładnie raz")
        positions[section] = matches[0]
    title, state, handoff, routing = (
        positions[section] for section in _RECORD_SECTIONS
    )
    if not title < state < handoff < routing:
        raise _record_error("wymagane polskie sekcje są w niepoprawnej kolejności")
    required_content = (
        ("stan i granica", body_lines[state + 1 : handoff]),
        ("handoff następnej sesji", body_lines[handoff + 1 : routing]),
        ("routing pamięci", body_lines[routing + 1 :]),
    )
    for label, section_lines in required_content:
        if not any(line.strip() for line in section_lines):
            raise _record_error(f"sekcja {label} jest pusta")


def _record_handoff_bytes(content: bytes) -> bytes:
    """Extract the exact persisted handoff bytes without treating it as markup."""

    prefix = "## Handoff następnej sesji\n\n".encode()
    suffix = "\n\n## Routing pamięci\n".encode()
    start = content.find(prefix)
    if start < 0:
        raise _record_error("brakuje sekcji handoffu")
    start += len(prefix)
    end = content.find(suffix, start)
    if end < 0:
        raise _record_error("brakuje końca sekcji handoffu")
    return content[start:end]


def _validate_record_file(path: Path) -> int:
    content = _read_regular_path(
        path,
        MAX_RECORD_BYTES,
        error=_record_error("plik nie jest bezpiecznym zwykłym rekordem"),
    )
    fields, body_lines = _record_frontmatter(content)
    record_contract = _record_contract(fields)
    filename = _CONTINUATION_FILENAME.fullmatch(path.name)
    if filename is None:
        raise _record_error("nazwa pliku nie odpowiada kontraktowi")
    stamp = filename.group("stamp")
    skill = filename.group("skill")
    continuation_id = filename.group("continuation_id")
    if (
        fields["continuation_contract"] != str(record_contract)
        or fields["type"] != "terminal-continuation"
        or fields["writer"] != WRITER_NAME
        or fields["continuation_id"] != continuation_id
        or fields["skill"] != skill
        or fields["memory_write"] != "available"
        or fields["portable_reference"] != f"vault:AI/Continuations/{path.name}"
    ):
        raise _record_error(
            "pola identyfikujące nie odpowiadają nazwie lub kontraktowi"
        )
    if (
        not _CONTINUATION_ID.fullmatch(fields["continuation_id"])
        or not _SKILL.fullmatch(fields["skill"])
        or not router._DIGEST.fullmatch(fields["terminal_key"])
        or not router._TIMESTAMP.fullmatch(fields["occurred_at"])
        or fields["terminal_outcome"] not in router._OUTCOMES
        or fields["terminal_state"] not in router._TERMINAL_STATES
        or not re.fullmatch(r"[a-z][a-z_]+", fields["primary_action"])
        or not re.fullmatch(r"[a-z][a-z_]+", fields["proactive_action"])
    ):
        raise _record_error("pola terminalne są niepoprawne")
    occurred_stamp = (
        fields["occurred_at"][:4]
        + fields["occurred_at"][5:7]
        + fields["occurred_at"][8:10]
        + "-"
        + fields["occurred_at"][11:13]
        + fields["occurred_at"][14:16]
        + fields["occurred_at"][17:19]
        + "Z"
    )
    if stamp != occurred_stamp:
        raise _record_error("timestamp nazwy nie odpowiada occurred_at")
    review_trigger = _record_json_field(fields, "review_trigger")
    try:
        router._require_literal_text(review_trigger, "record.review_trigger")
    except router.TerminalContinuationError as exc:
        raise _record_error(f"review_trigger jest niepoprawny ({exc.code})") from exc
    _validate_record_references(fields)
    _validate_record_sections(body_lines)
    if record_contract == CONTRACT_VERSION:
        if (
            not router._DIGEST.fullmatch(fields["handoff_digest"])
            or fields["handoff_delivery"] != router.HANDOFF_DELIVERY_HOST_REQUIRED
        ):
            raise _record_error(
                "v2 nie ma poprawnego handoff_digest albo handoff_delivery"
            )
        expected_handoff_digest = (
            "sha256:" + hashlib.sha256(_record_handoff_bytes(content)).hexdigest()
        )
        if fields["handoff_digest"] != expected_handoff_digest:
            raise _record_error(
                "handoff_digest nie odpowiada dokładnym bajtom handoffu"
            )
    if "## Findings" in body_lines or '"event_id"' in content.decode("utf-8"):
        raise _record_error("rekord zawiera niedozwolony report albo event body")
    return record_contract


def _validate_record_cli(arguments: list[str]) -> int:
    try:
        if len(arguments) != 2 or arguments[0] != "--validate-record":
            raise _record_error(
                "walidator wymaga --validate-record z absolutną ścieżką"
            )
        raw_path = arguments[1]
        if (
            not raw_path
            or not os.path.isabs(raw_path)
            or os.path.normpath(raw_path) != raw_path
        ):
            raise _record_error("ścieżka rekordu musi być kanoniczna i absolutna")
        contract = _validate_record_file(Path(raw_path))
    except WriterError as error:
        _result_line({"valid": False, "code": error.code})
        return 1
    _result_line({"valid": True, "contract": contract})
    return 0


def _matching_identity_records(
    continuations_fd: int, continuation_id: str
) -> list[tuple[str, bytes]]:
    try:
        names = os.listdir(continuations_fd)
    except OSError as exc:
        raise WriterError(
            "write_failed",
            "WRITE_OPEN_FAILED",
            "Nie można odczytać istniejących kontynuacji do kontroli idempotencji.",
            "Sprawdź lokalne uprawnienia AI/Continuations/.",
        ) from exc
    if len(names) > MAX_CONTINUATIONS + 1:
        raise WriterError(
            "blocked",
            "CONTINUATIONS_PATH_INVALID",
            "Katalog AI/Continuations/ przekracza bezpieczny limit skanowania.",
            "Przenieś lub zarchiwizuj rekordy przez świadomą konserwację vaultu.",
        )
    matches: list[tuple[str, bytes]] = []
    needle = continuation_id.encode("ascii")
    invalid = WriterError(
        "blocked",
        "CONTINUATIONS_PATH_INVALID",
        "AI/Continuations/ zawiera dowiązanie albo nieprawidłowy rekord.",
        "Przywróć bezpieczny append-only katalog kontynuacji.",
    )
    for name in sorted(names):
        if name == "__manifest.md" or not name.endswith(".md"):
            continue
        content = _read_regular_at(
            continuations_fd, name, MAX_RECORD_BYTES, error=invalid
        )
        if needle in content:
            matches.append((name, content))
    return matches


def _write_result(
    prepared: dict[str, Any], *, created: bool, portable_reference: str
) -> dict[str, object]:
    return {
        "written": True,
        "created": created,
        "continuation_id": prepared["continuation_id"],
        "handoff_digest": prepared["handoff_digest"],
        "memory_write": "available",
        "handoff_delivery": router.HANDOFF_DELIVERY_HOST_REQUIRED,
        "portable_reference": portable_reference,
        "handoff": prepared["handoff"],
    }


def _write_prepared(layout: VaultLayout, prepared: dict[str, Any]) -> dict[str, object]:
    filename = _continuation_filename(prepared)
    portable_reference = f"vault:AI/Continuations/{filename}"
    expected = _record_bytes(prepared, portable_reference)
    continuation_id = prepared["continuation_id"]
    assert isinstance(continuation_id, str)
    continuations_fd, created_directory = _open_or_create_continuations(layout)
    try:
        _ensure_manifest(continuations_fd, create_if_missing=created_directory)
        existing = _matching_identity_records(continuations_fd, continuation_id)
        if existing:
            if len(existing) == 1 and existing[0] == (filename, expected):
                return _write_result(
                    prepared, created=False, portable_reference=portable_reference
                )
            raise WriterError(
                "blocked",
                "COLLISION_CONFLICT",
                "Istnieje inny rekord o tym samym continuation_id albo innych bajtach.",
                "Nie nadpisuj go; sprawdź konflikt i przygotuj nową terminalną granicę zakresu.",
            )
        created = _publish_exclusive(continuations_fd, filename, expected)
        if not created:
            existing = _matching_identity_records(continuations_fd, continuation_id)
            if len(existing) == 1 and existing[0] == (filename, expected):
                return _write_result(
                    prepared, created=False, portable_reference=portable_reference
                )
            raise WriterError(
                "blocked",
                "COLLISION_CONFLICT",
                "Wyścig zapisu wykrył niezgodny rekord o tym samym continuation_id.",
                "Nie nadpisuj go; sprawdź konflikt i przygotuj nową terminalną granicę zakresu.",
            )
        return _write_result(
            prepared, created=True, portable_reference=portable_reference
        )
    finally:
        os.close(continuations_fd)


def _failure(
    error: WriterError, handoff: str, prepared: dict[str, Any] | None = None
) -> dict[str, object]:
    result: dict[str, object] = {
        "written": False,
        "memory_write": error.memory_write,
        "handoff_delivery": router.HANDOFF_DELIVERY_HOST_REQUIRED,
        "handoff_digest": router.handoff_digest(handoff),
        "code": error.code,
        "reason": error.reason,
        "unblock": error.unblock,
        "handoff": handoff,
    }
    if prepared is not None:
        result["continuation_id"] = prepared["continuation_id"]
        result["terminal_key"] = prepared["terminal_key"]
    return result


def main(argv: list[str] | None = None) -> int:
    """Run the machine-readable writer protocol without emitting diagnostics."""

    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments[:1] == ["--validate-record"]:
        return _validate_record_cli(arguments)
    handoff = _generic_handoff()
    prepared_candidate: dict[str, Any] | None = None
    layout: VaultLayout | None = None
    try:
        request_path = _parse_request_path(arguments)
        prepared_candidate = _safe_prepared_candidate(request_path)
        if prepared_candidate is not None:
            candidate_handoff = prepared_candidate["handoff"]
            assert isinstance(candidate_handoff, str)
            handoff = candidate_handoff
        config = _load_config()
        layout = _validate_vault(config)
        prepared = _prepare_request(request_path)
        prepared_candidate = prepared
        handoff = prepared["handoff"]
        assert isinstance(handoff, str)
        _result_line(_write_prepared(layout, prepared))
        return 0
    except WriterError as error:
        _result_line(_failure(error, handoff, prepared_candidate))
        return 1
    except Exception:
        unexpected_error = WriterError(
            "write_failed",
            "WRITE_OPEN_FAILED",
            "Wystąpił nieoczekiwany lokalny błąd zapisu kontynuacji.",
            "Sprawdź lokalną pamięć i ponów ten sam zestaw danych bez zmiany grafu.",
        )
        _result_line(_failure(unexpected_error, handoff, prepared_candidate))
        return 1
    finally:
        if layout is not None:
            layout.close()


if __name__ == "__main__":
    raise SystemExit(main())
