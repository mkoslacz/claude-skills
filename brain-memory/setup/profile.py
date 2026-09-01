#!/usr/bin/env python3
"""The strict, shared brain-memory machine-profile contract.

The shell entry points deliberately keep policy here.  This module has no
filesystem writes and only understands the two transports that are part of
the supported bootstrap: local stdio and strict SSH.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # macOS installations still shipping 3.9/3.10
    tomllib = None  # type: ignore[assignment]


SCHEMA_VERSION = 1
MCP_NAME = "openclaw_memory"
LOCAL_PYTHON = "/usr/local/bin/python3"
REMOTE_OPENCLAW = "/usr/local/bin/openclaw"
DEFAULT_REMOTE_HOST = "macbook-bot-mateusz"
DEFAULT_REMOTE_USER = "botmateusz"
DEFAULT_CONNECT_TIMEOUT = "10"
DEFAULT_TIMEOUT = 150
STRICT_OPTIONS = ["BatchMode=yes", "StrictHostKeyChecking=yes", "ConnectTimeout=10"]
REQUIRED_ENV = {
    "OPENCLAW_MCP_REMOTE_OPENCLAW": "/usr/local/bin/openclaw",
    "OPENCLAW_MCP_DEFAULT_AGENT": "main",
    "OPENCLAW_MCP_CANONICAL_AGENT": "main",
    "OPENCLAW_MCP_ARTIFACT_CORPORA": "impl-guides,audits",
    "OPENCLAW_MCP_TIMEOUT_SEC": "150",
}


class ProfileError(ValueError):
    """A field-level profile/configuration error."""


def _error(path: str, message: str) -> ProfileError:
    return ProfileError(f"{path}: {message}")


def _object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise _error(path, "oczekiwano obiektu")
    return value


def _string(value: Any, path: str, *, absolute: bool = False) -> str:
    if not isinstance(value, str) or not value:
        raise _error(path, "oczekiwano niepustego tekstu")
    if absolute and not os.path.isabs(value):
        raise _error(path, "ścieżka musi być absolutna")
    return value


def _safe_endpoint_path(value: str, path: str) -> str:
    if not re.fullmatch(r"/[A-Za-z0-9._/-]+/ssh_memory_server\.py", value):
        raise _error(path, "musi być bezpieczną absolutną ścieżką ssh_memory_server.py")
    return value


def _exact_keys(value: dict[str, Any], expected: set[str], path: str) -> None:
    extra = sorted(set(value) - expected)
    missing = sorted(expected - set(value))
    if missing:
        raise _error(path, f"brak pola/pól: {', '.join(missing)}")
    if extra:
        raise _error(path, f"nieznane pole/pola: {', '.join(extra)}")


def _env(value: Any, path: str) -> dict[str, str]:
    obj = _object(value, path)
    if set(obj) != set(REQUIRED_ENV):
        raise _error(path, "wymagane są dokładnie wartości agenta i korpusów MCP")
    result: dict[str, str] = {}
    for key, expected in REQUIRED_ENV.items():
        got = _string(obj.get(key), f"{path}.{key}")
        if got != expected:
            raise _error(f"{path}.{key}", f"oczekiwano {expected!r}")
        result[key] = got
    return result


def _local(endpoint: Any) -> dict[str, Any]:
    obj = _object(endpoint, "brain_memory.local_stdio")
    _exact_keys(obj, {"command", "args", "env", "timeout"}, "brain_memory.local_stdio")
    command = _string(obj["command"], "brain_memory.local_stdio.command", absolute=True)
    if command != LOCAL_PYTHON:
        raise _error("brain_memory.local_stdio.command", f"oczekiwano {LOCAL_PYTHON!r}")
    args = obj["args"]
    if not isinstance(args, list) or len(args) != 1:
        raise _error(
            "brain_memory.local_stdio.args", "wymagany jest jeden argument server"
        )
    server = _string(args[0], "brain_memory.local_stdio.args[0]", absolute=True)
    _safe_endpoint_path(server, "brain_memory.local_stdio.args[0]")
    env = _env(obj["env"], "brain_memory.local_stdio.env")
    timeout = obj["timeout"]
    if type(timeout) is not int or timeout != DEFAULT_TIMEOUT:
        raise _error("brain_memory.local_stdio.timeout", "oczekiwano liczby 150")
    return {"command": command, "args": [server], "env": env, "timeout": timeout}


def _remote(endpoint: Any) -> dict[str, Any]:
    obj = _object(endpoint, "brain_memory.remote_ssh")
    _exact_keys(
        obj,
        {"user", "host", "options", "command"},
        "brain_memory.remote_ssh",
    )
    user = _string(obj["user"], "brain_memory.remote_ssh.user")
    host = _string(obj["host"], "brain_memory.remote_ssh.host")
    if any(character.isspace() or ord(character) < 32 for character in user + host):
        raise _error(
            "brain_memory.remote_ssh", "user i host nie mogą zawierać białych znaków"
        )
    options = obj["options"]
    if options != STRICT_OPTIONS:
        raise _error(
            "brain_memory.remote_ssh.options",
            "muszą być dokładnie BatchMode=yes, StrictHostKeyChecking=yes, ConnectTimeout=10",
        )
    command = _string(obj["command"], "brain_memory.remote_ssh.command")
    expected_prefix = (
        "OPENCLAW_MCP_REMOTE_OPENCLAW=/usr/local/bin/openclaw "
        "OPENCLAW_MCP_DEFAULT_AGENT=main /usr/local/bin/python3 "
    )
    server = command[len(expected_prefix) :]
    if not command.startswith(expected_prefix) or not re.fullmatch(
        r"/[A-Za-z0-9._/-]+/ssh_memory_server\.py", server
    ):
        raise _error(
            "brain_memory.remote_ssh.command",
            "musi uruchamiać ssh_memory_server.py z agentem main",
        )
    return {"user": user, "host": host, "options": list(options), "command": command}


def normalize(config: Any) -> dict[str, Any]:
    root = _object(config, "config")
    bm = _object(root.get("brain_memory"), "brain_memory")
    common = {"schema_version", "vault_root", "profile"}
    _exact_keys(bm, common | {"local_stdio", "remote_ssh"} & set(bm), "brain_memory")
    if bm["schema_version"] != SCHEMA_VERSION:
        raise _error("brain_memory.schema_version", f"oczekiwano {SCHEMA_VERSION}")
    vault = _string(bm["vault_root"], "brain_memory.vault_root", absolute=True)
    profile = bm["profile"]
    if profile not in {"local_stdio", "remote_ssh"}:
        raise _error("brain_memory.profile", "dozwolone: local_stdio, remote_ssh")
    if profile == "local_stdio":
        if "remote_ssh" in bm:
            raise _error("brain_memory.remote_ssh", "nie może istnieć dla local_stdio")
        if "local_stdio" not in bm:
            raise _error("brain_memory.local_stdio", "brak endpointu profilu")
        endpoint = _local(bm["local_stdio"])
    else:
        if "local_stdio" in bm:
            raise _error("brain_memory.local_stdio", "nie może istnieć dla remote_ssh")
        if "remote_ssh" not in bm:
            raise _error("brain_memory.remote_ssh", "brak endpointu profilu")
        endpoint = _remote(bm["remote_ssh"])
    return {
        "schema_version": SCHEMA_VERSION,
        "vault_root": vault,
        "profile": profile,
        "endpoint": endpoint,
    }


def load(path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ProfileError(f"brak współdzielonej konfiguracji {path}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise ProfileError(f"nie można odczytać {path}: {exc}") from exc
    return raw, normalize(raw)


def render(profile: dict[str, Any], client: str) -> dict[str, Any]:
    if client not in {"codex", "claude"}:
        raise ProfileError("client: dozwolone: codex, claude")
    endpoint = profile["endpoint"]
    if profile["profile"] == "local_stdio":
        return {
            "type": "stdio",
            "command": endpoint["command"],
            "args": list(endpoint["args"]),
            "env": dict(endpoint["env"]),
        }
    args: list[str] = []
    for option in endpoint["options"]:
        args.extend(["-o", option])
    args.extend([f"{endpoint['user']}@{endpoint['host']}", endpoint["command"]])
    return {"type": "stdio", "command": "ssh", "args": args}


def validate_entry(profile: dict[str, Any], client: str, entry: Any) -> None:
    expected = render(profile, client)
    actual = _object(entry, f"{client} MCP")
    # Client files may carry harmless client-owned metadata, but transport keys
    # and all values emitted by this contract must be exact.
    for key, value in expected.items():
        if client == "codex" and key == "type":
            continue
        if actual.get(key) != value:
            raise ProfileError(f"{client} MCP {key}: wpis nie odpowiada profilowi")


def _codex_entry(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
        data = tomllib.loads(text) if tomllib is not None else _minimal_toml(text)
    except (OSError, ValueError, SyntaxError) as exc:
        raise ProfileError(
            f"nie można odczytać konfiguracji Codexa {path}: {exc}"
        ) from exc
    servers = data.get("mcp_servers") or data.get("mcpServers")
    if not isinstance(servers, dict) or MCP_NAME not in servers:
        raise ProfileError(f"brak MCP {MCP_NAME} w {path}")
    return servers[MCP_NAME]


def _minimal_toml(text: str) -> dict[str, Any]:
    """Parse the small, machine-written MCP subset on Python < 3.11."""
    root: dict[str, Any] = {}
    current: dict[str, Any] = root
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = root
            for part in line[1:-1].split("."):
                key = part.strip('"')
                current = current.setdefault(key, {})
            continue
        if "=" not in line:
            raise ValueError("niepoprawna linia TOML")
        key, value = (item.strip() for item in line.split("=", 1))
        parsed = ast.literal_eval(value)
        current[key.strip('"')] = parsed
    return root


def validate_file(profile: dict[str, Any], client: str, path: Path) -> None:
    if not path.is_file():
        raise ProfileError(f"brak pliku konfiguracji {path}")
    if client == "codex":
        entry = _codex_entry(path)
    else:
        try:
            root = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ProfileError(
                f"nie można odczytać konfiguracji Claude {path}: {exc}"
            ) from exc
        servers = root.get("mcpServers") if isinstance(root, dict) else None
        entry = servers.get(MCP_NAME) if isinstance(servers, dict) else None
    validate_entry(profile, client, entry)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("resolve", "render"):
        p = sub.add_parser(name)
        p.add_argument("--config", required=True, type=Path)
        if name == "render":
            p.add_argument("--client", required=True, choices=("codex", "claude"))
    p = sub.add_parser("validate-file")
    p.add_argument("--config", required=True, type=Path)
    p.add_argument("--client", required=True, choices=("codex", "claude"))
    p.add_argument("--file", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        _, profile = load(args.config)
        if args.command == "resolve":
            result = profile
        elif args.command == "render":
            result = render(profile, args.client)
        else:
            validate_file(profile, args.client, args.file)
            result = {"valid": True, "client": args.client}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except ProfileError as exc:
        print(f"Błąd profilu: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
