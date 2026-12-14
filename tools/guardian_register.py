#!/usr/bin/env python3
"""Register trusted toolkit roots and install the shared guardian bridge."""

from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import time
from datetime import datetime
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import tomllib
except ModuleNotFoundError:  # Python before 3.11 can still register Claude trust.
    tomllib = None  # type: ignore[assignment]

LOCK_WAIT_SECONDS = 10.0
CLAUDE_DEFAULTS: dict[str, Any] = {
    "allowedTools": [],
    "mcpContextUris": [],
    "mcpServers": {},
    "enabledMcpjsonServers": [],
    "disabledMcpjsonServers": [],
    "hasTrustDialogAccepted": True,
    "hasClaudeMdExternalIncludesApproved": False,
    "hasClaudeMdExternalIncludesWarningShown": False,
}
COPY_FILES = (
    ("guardian_host.py", "guardian_host.py"),
    ("codex", "codex"),
    ("__init__.py", "../tools/__init__.py"),
    ("launch_preconditions.py", "../tools/launch_preconditions.py"),
)


class RegistrationError(Exception):
    """A refusal that is safe to report as one runtime status line."""


def _atomic_replace(path: Path, payload: bytes, mode: int) -> None:
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, mode)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.close(descriptor)
        temporary.unlink(missing_ok=True)
        raise


def _backup(path: Path) -> Path:
    while True:
        now = datetime.now()
        timestamp = now.strftime("%Y%m%d-%H%M%S")
        backup = path.with_name(f"{path.name}.plumbrule-backup-{timestamp}")
        if not backup.exists() and not backup.is_symlink():
            shutil.copy2(path, backup)
            return backup
        time.sleep(max(0.01, (1_000_000 - now.microsecond) / 1_000_000))


def _claude_path() -> Path:
    config_dir = os.environ.get("CLAUDE_CONFIG_DIR")
    home = Path(config_dir) if config_dir else Path.home()
    return home / ".claude.json"


def _register_claude(root: str) -> str:
    path = _claude_path()
    if not path.is_file():
        return "skipped — configuration file is absent"

    lock = Path(f"{path}.lock")
    deadline = time.monotonic() + LOCK_WAIT_SECONDS
    owns_lock = False
    while not owns_lock:
        try:
            lock.mkdir()
            owns_lock = True
        except FileExistsError:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RegistrationError(f"timed out waiting for {lock}") from None
            time.sleep(min(0.1, remaining))

    try:
        try:
            old_text = path.read_text(encoding="utf-8")
            old_document = json.loads(old_text)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise RegistrationError(
                f"cannot read JSON configuration: {error}"
            ) from error
        if not isinstance(old_document, dict):
            raise RegistrationError("JSON configuration is not an object")

        original_document = copy.deepcopy(old_document)
        projects = old_document.get("projects")
        if "projects" not in old_document:
            projects = {}
            old_document["projects"] = projects
        if not isinstance(projects, dict):
            raise RegistrationError("projects is not an object")
        entry = projects.get(root)
        entry_was_absent = root not in projects
        if entry_was_absent:
            entry = copy.deepcopy(CLAUDE_DEFAULTS)
            projects[root] = entry
        elif not isinstance(entry, dict):
            raise RegistrationError(f"project entry for {root} is not an object")
        elif entry.get("hasTrustDialogAccepted") is True:
            return "unchanged"
        else:
            entry["hasTrustDialogAccepted"] = True

        new_document = old_document
        expected_document = copy.deepcopy(original_document)
        expected_projects = expected_document.get("projects")
        if not isinstance(expected_projects, dict):
            expected_projects = {}
            expected_document["projects"] = expected_projects
        if entry_was_absent:
            expected_projects[root] = copy.deepcopy(CLAUDE_DEFAULTS)
        else:
            expected_entry = expected_projects[root]
            if not isinstance(expected_entry, dict):
                raise RegistrationError(f"project entry for {root} is not an object")
            expected_entry["hasTrustDialogAccepted"] = True
        if expected_document != new_document:
            raise RegistrationError("JSON document changed outside the trust key")
        updated_entry = new_document["projects"][root]
        if updated_entry.get("hasTrustDialogAccepted") is not True:
            raise RegistrationError("trust key did not read back as true")
        payload = (
            json.dumps(new_document, ensure_ascii=False, indent=2) + "\n"
        ).encode("utf-8")
        try:
            _backup(path)
            _atomic_replace(path, payload, 0o600)
        except (OSError, RegistrationError) as error:
            raise RegistrationError(f"cannot write configuration: {error}") from error
        return "written"
    finally:
        if owns_lock:
            with contextlib.suppress(OSError):
                lock.rmdir()


def _codex_path() -> Path:
    codex_home = os.environ.get("CODEX_HOME")
    home = Path(codex_home) if codex_home else Path.home() / ".codex"
    return home / "config.toml"


def _codex_table_header(root: str) -> str:
    return f"[projects.{json.dumps(root, ensure_ascii=False)}]"


def _insert_codex_trust(text: str, root: str, document: dict[str, Any]) -> str:
    lines = text.splitlines(keepends=True)
    header = _codex_table_header(root)
    table_line = None
    for index, line in enumerate(lines):
        candidate = line.rstrip("\r\n").strip()
        if candidate == header or (
            candidate.startswith(header)
            and candidate[len(header) :].lstrip().startswith("#")
        ):
            table_line = index
            break
    newline = "\r\n" if "\r\n" in text else "\n"
    if table_line is not None:
        lines.insert(table_line + 1, f'trust_level = "trusted"{newline}')
        return "".join(lines)

    projects = document.get("projects")
    if isinstance(projects, dict) and root in projects:
        raise RegistrationError(
            "project table exists but its header could not be located"
        )
    separator = "" if not text or text.endswith(("\n", "\r")) else newline
    return f'{text}{separator}{header}{newline}trust_level = "trusted"{newline}'


def _parse_toml(text: str) -> dict[str, Any]:
    if tomllib is None:
        raise RegistrationError("tomllib is unavailable")
    value = tomllib.loads(text)
    if not isinstance(value, dict):
        raise RegistrationError("TOML document is not a table")
    return value


def _register_codex(root: str) -> str:
    path = _codex_path()
    if not path.is_file():
        return "skipped — configuration file is absent"
    try:
        old_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise RegistrationError(f"cannot read TOML configuration: {error}") from error

    try:
        old_document = _parse_toml(old_text)
    except (RegistrationError, ValueError) as error:
        raise RegistrationError(f"cannot parse TOML configuration: {error}") from error
    projects = old_document.get("projects", {})
    entry = projects.get(root) if isinstance(projects, dict) else None
    if isinstance(entry, dict) and "trust_level" in entry:
        value = entry["trust_level"]
        if value == "trusted":
            return "unchanged"
        return (
            f'skipped — trust_level is "{value}"; '
            "an explicit value is never overwritten"
        )

    try:
        new_text = _insert_codex_trust(old_text, root, old_document)
        new_document = _parse_toml(new_text)
    except (RegistrationError, ValueError) as error:
        raise RegistrationError(f"cannot write valid TOML: {error}") from error
    new_projects = new_document.get("projects")
    new_entry = new_projects.get(root) if isinstance(new_projects, dict) else None
    expected_document = copy.deepcopy(old_document)
    expected_projects = expected_document.get("projects")
    if not isinstance(expected_projects, dict):
        expected_projects = {}
        expected_document["projects"] = expected_projects
    expected_entry = expected_projects.get(root)
    if not isinstance(expected_entry, dict):
        expected_entry = {}
        expected_projects[root] = expected_entry
    expected_entry["trust_level"] = "trusted"
    if (
        expected_document != new_document
        or not isinstance(new_entry, dict)
        or new_entry.get("trust_level") != "trusted"
    ):
        raise RegistrationError("TOML document changed outside the trust key")

    try:
        _backup(path)
        _atomic_replace(path, new_text.encode("utf-8"), 0o600)
    except (OSError, RegistrationError) as error:
        raise RegistrationError(f"cannot write configuration: {error}") from error
    return "written"


def _inside(path: Path, root: Path) -> bool:
    try:
        return os.path.commonpath((str(path), str(root))) == str(root)
    except ValueError:
        return False


def _toolkit_candidate(root: Path) -> bool:
    return (
        (root / "version.txt").is_file()
        and (root / "references" / "finding_guard.py").is_file()
        and (root / "tools" / "codex").is_file()
    )


def _copy_bin_directory(root: str) -> Path:
    xdg_data_home = os.environ.get("XDG_DATA_HOME")
    if xdg_data_home and os.path.isabs(xdg_data_home):
        data_home = Path(xdg_data_home)
    else:
        data_home = Path.home() / ".local" / "share"
    bin_dir = data_home / "plumbrule" / "bin"
    canonical_root = Path(root)
    resolved_bin = Path(os.path.realpath(bin_dir))
    resolved_parent = Path(os.path.realpath(bin_dir.parent))
    if _inside(resolved_bin, canonical_root) or _inside(
        resolved_parent, canonical_root
    ):
        raise RegistrationError("copy destination is inside the toolkit root")
    return bin_dir


def _mkdir_mode_755(path: Path) -> None:
    missing: list[Path] = []
    current = path
    while not current.exists():
        missing.append(current)
        current = current.parent
    for directory in reversed(missing):
        directory.mkdir(mode=0o755)
        directory.chmod(0o755)


def _install_copy(source: Path, target: Path) -> bool:
    if (
        target.is_file()
        and not target.is_symlink()
        and stat.S_IMODE(target.stat().st_mode) == 0o555
        and target.read_bytes() == source.read_bytes()
    ):
        return False
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
    )
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o555)
        with (
            source.open("rb") as source_file,
            os.fdopen(descriptor, "wb") as target_file,
        ):
            shutil.copyfileobj(source_file, target_file)
            target_file.flush()
            os.fsync(target_file.fileno())
        os.replace(temporary, target)
    except BaseException:
        with contextlib.suppress(OSError):
            os.close(descriptor)
        temporary.unlink(missing_ok=True)
        raise
    return True


def _install_wrapper(root: str) -> tuple[str, Path | None]:
    root_path = Path(root)
    if not _toolkit_candidate(root_path):
        return "skipped — not a toolkit root", None
    try:
        bin_dir = _copy_bin_directory(root)
        sources = [root_path / "tools" / source for source, _ in COPY_FILES]
        missing = [str(source) for source in sources if not source.is_file()]
        if missing:
            raise RegistrationError(f"missing source: {missing[0]}")
        _mkdir_mode_755(bin_dir)
        _mkdir_mode_755(bin_dir.parent / "tools")
        destinations = [bin_dir / target for _, target in COPY_FILES]
        changed = False
        for source, target in zip(sources, destinations, strict=True):
            changed = _install_copy(source, target) or changed
        return ("written" if changed else "unchanged"), bin_dir
    except (OSError, RegistrationError) as error:
        return f"refused — {error}", None


def _rule_text(root: str, bin_dir: Path) -> str:
    tokens = [str(bin_dir / "guardian_host.py"), "--root", root]
    encoded = ", ".join(json.dumps(token, ensure_ascii=False) for token in tokens)
    return (
        "# Managed by plumbrule `tools/guardian_register.py`; "
        "rerun `./install.sh` to refresh.\n"
        f'prefix_rule(pattern=[{encoded}], decision="allow")\n'
    )


def _write_rules(root: str, bin_dir: Path) -> tuple[str, Path]:
    codex_home = os.environ.get("CODEX_HOME")
    home = Path(codex_home) if codex_home else Path.home() / ".codex"
    digest = hashlib.sha256(root.encode("utf-8")).hexdigest()[:12]
    target = home / "rules" / f"plumbrule-guardian-{digest}.rules"
    payload = _rule_text(root, bin_dir).encode("utf-8")
    try:
        if target.is_file() and target.read_bytes() == payload:
            return "unchanged", target
        _mkdir_mode_755(target.parent)
        _atomic_replace(target, payload, 0o600)
    except OSError as error:
        raise RegistrationError(f"cannot write rules file: {error}") from error
    return "written", target


def _status_line(runtime: str, root: str, status: str) -> None:
    print(f"{runtime} {root}: {status}")


def _register(root: str) -> int:
    refused = False
    for runtime, skip_var, register in (
        ("claude trust", "SKIP_CLAUDE", _register_claude),
        ("codex trust", "SKIP_CODEX", _register_codex),
    ):
        if os.environ.get(skip_var):
            _status_line(runtime, root, "skipped — disabled by environment")
            if runtime == "codex trust":
                _status_line("codex wrapper", root, "skipped — Codex trust is disabled")
                _status_line("codex rules", root, "skipped — Codex trust is disabled")
            continue
        try:
            result = register(root)
        except (RegistrationError, OSError) as error:
            result = f"refused — {error}"
            refused = True
        _status_line(runtime, root, result)
        if runtime != "codex trust":
            continue
        if result not in {"written", "unchanged"}:
            _status_line(
                "codex wrapper", root, "skipped — Codex trust is not registered"
            )
            _status_line("codex rules", root, "skipped — Codex trust is not registered")
            continue

        wrapper_status, bin_dir = _install_wrapper(root)
        _status_line(
            "codex wrapper",
            root,
            f"{wrapper_status}: {bin_dir}" if bin_dir else wrapper_status,
        )
        if bin_dir is None or wrapper_status.startswith("refused"):
            _status_line("codex rules", root, "skipped — installed copy is unavailable")
            refused = refused or wrapper_status.startswith("refused")
            continue
        try:
            rules_status, rules_path = _write_rules(root, bin_dir)
            _status_line("codex rules", root, f"{rules_status}: {rules_path}")
        except RegistrationError as error:
            _status_line("codex rules", root, f"refused — {error}")
            refused = True
    return 1 if refused else 0


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 2 or arguments[0] != "--root":
        print("guardian_register: expected --root <absolute folder>", file=sys.stderr)
        return 2
    supplied_root = arguments[1]
    if not os.path.isabs(supplied_root) or not os.path.isdir(supplied_root):
        print(
            f"guardian_register: invalid root {supplied_root!r}; "
            "expected an absolute existing directory",
            file=sys.stderr,
        )
        return 2
    root = os.path.realpath(supplied_root)
    if os.getenv("CODEX_THREAD_ID"):
        from tools import guardian_host

        try:
            guardian_host.require_management(guardian_host.observe_caller())
        except guardian_host.GuardianHostRefusal as error:
            print(f"guardian_register: {error}", file=sys.stderr)
            return 2
    return _register(root)


if __name__ == "__main__":
    raise SystemExit(main())
