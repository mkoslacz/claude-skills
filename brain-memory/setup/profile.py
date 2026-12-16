#!/usr/bin/env python3
"""The strict, shared brain-memory machine-profile contract.

The shell entry points deliberately keep policy here.  This module has no
filesystem writes. It supports local stdio, strict SSH and Streamable HTTP.
"""

from __future__ import annotations

import argparse
import ast
import json
import http.client
import ipaddress
import os
import re
import sys
from contextlib import closing
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

try:  # Python 3.11+
    import tomllib
except ModuleNotFoundError:  # macOS installations still shipping 3.9/3.10
    tomllib = None  # type: ignore[assignment]


SCHEMA_VERSION = 1
MCP_NAME = "openclaw_memory"
HTTP_PROFILE = "brain_vault_http"
HTTP_MCP_NAME = "brain-vault"
HTTP_DEFAULT_TIMEOUT = 30
HTTP_PROTOCOL = "2025-03-26"
MAX_HTTP_REPLY = 1_048_576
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


def _http(endpoint: Any) -> dict[str, Any]:
    path = f"brain_memory.{HTTP_PROFILE}"
    obj = {
        "mcp_name": HTTP_MCP_NAME,
        "timeout": HTTP_DEFAULT_TIMEOUT,
        **_object(endpoint, path),
    }
    _exact_keys(obj, {"mcp_name", "url", "timeout"}, path)
    if obj["mcp_name"] != HTTP_MCP_NAME:
        raise _error(f"{path}.mcp_name", f"oczekiwano {HTTP_MCP_NAME!r}")
    timeout = obj["timeout"]
    if type(timeout) is not int or not 5 <= timeout <= 120:
        raise _error(f"{path}.timeout", "oczekiwano liczby całkowitej 5–120")
    url = _string(obj["url"], f"{path}.url")
    if any(char.isspace() or not char.isprintable() for char in url) or any(
        char in url for char in "?#\\"
    ):
        raise _error(f"{path}.url", "niedozwolony znak w URL")
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError as exc:
        raise _error(f"{path}.url", str(exc)) from exc
    host = parsed.hostname
    if host is None or not parsed.netloc.isascii() or parsed.username is not None:
        raise _error(f"{path}.url", "wymagany host bez danych użytkownika")
    if parsed.netloc.startswith("["):
        authority = re.fullmatch(r"\[([A-Fa-f0-9:.]+)\](?::[0-9]+)?", parsed.netloc)
        if authority is None:
            raise _error(f"{path}.url", "niepoprawny adres IPv6")
        try:
            ipaddress.IPv6Address(authority[1])
        except ValueError as exc:
            raise _error(f"{path}.url", "niepoprawny adres IPv6") from exc
    else:
        label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
        if len(host) > 253 or not re.fullmatch(
            rf"{label}(?:\.{label})*\.?", host, flags=re.ASCII
        ):
            raise _error(f"{path}.url", "niepoprawna nazwa hosta")
    if (
        not re.fullmatch(
            r"(?:/[A-Za-z0-9._~!$&'()*+,;=:@/-]*|/)(?:%[A-Fa-f0-9]{2}[A-Za-z0-9._~!$&'()*+,;=:@/-]*)*",
            parsed.path,
        )
        or parsed.netloc.endswith(":")
        or port == 0
        or (
            parsed.scheme != "https"
            and not (
                parsed.scheme == "http"
                and host in {"127.0.0.1", "localhost"}
                and port is not None
            )
        )
    ):
        raise _error(
            f"{path}.url",
            "wymagany HTTPS z hostem i ścieżką lub HTTP loopback z portem i ścieżką",
        )
    return obj


PROFILE_ENDPOINTS = {"local_stdio": _local, "remote_ssh": _remote, HTTP_PROFILE: _http}


def normalize(config: Any) -> dict[str, Any]:
    root = _object(config, "config")
    bm = _object(root.get("brain_memory"), "brain_memory")
    common = {"schema_version", "vault_root", "profile"}
    _exact_keys(bm, common | PROFILE_ENDPOINTS.keys() & bm.keys(), "brain_memory")
    if type(bm["schema_version"]) is not int or bm["schema_version"] != SCHEMA_VERSION:
        raise _error("brain_memory.schema_version", f"oczekiwano {SCHEMA_VERSION}")
    vault = _string(bm["vault_root"], "brain_memory.vault_root", absolute=True)
    profile = bm["profile"]
    if not isinstance(profile, str) or profile not in PROFILE_ENDPOINTS:
        raise _error(
            "brain_memory.profile",
            "dozwolone: local_stdio, remote_ssh, brain_vault_http",
        )
    for other in sorted((PROFILE_ENDPOINTS.keys() & bm.keys()) - {profile}):
        raise _error(f"brain_memory.{other}", f"nie może istnieć dla {profile}")
    if profile not in bm:
        raise _error(f"brain_memory.{profile}", "brak endpointu profilu")
    return {
        "schema_version": SCHEMA_VERSION,
        "vault_root": vault,
        "profile": profile,
        "endpoint": PROFILE_ENDPOINTS[profile](bm[profile]),
    }


def _mcp_name(profile: dict[str, Any]) -> str:
    return (
        profile["endpoint"]["mcp_name"]
        if profile["profile"] == HTTP_PROFILE
        else MCP_NAME
    )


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
    if profile["profile"] == HTTP_PROFILE:
        entry = {"url": endpoint["url"]}
        if client == "claude":
            entry["type"] = "http"
        return entry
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
    if profile["profile"] == HTTP_PROFILE and (
        actual.keys() & {"command", "args", "env"}
        or actual.get("type", "http") != "http"
    ):
        raise ProfileError(f"{client} MCP: oczekiwano transportu HTTP")
    if profile["profile"] != HTTP_PROFILE and "url" in actual:
        raise ProfileError(f"{client} MCP: oczekiwano transportu stdio")
    for key, value in expected.items():
        if client == "codex" and key == "type":
            continue
        if actual.get(key) != value:
            raise ProfileError(f"{client} MCP {key}: wpis nie odpowiada profilowi")


def _codex_servers(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
        data = tomllib.loads(text) if tomllib is not None else _minimal_toml(text)
    except (OSError, ValueError, SyntaxError) as exc:
        raise ProfileError(
            f"nie można odczytać konfiguracji Codexa {path}: {exc}"
        ) from exc
    servers = data.get("mcp_servers", data.get("mcpServers", {}))
    return _object(servers, "Codex MCP servers")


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


def _registered_servers(client: str, path: Path) -> dict[str, Any]:
    if client == "codex":
        return _codex_servers(path)
    try:
        root = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ProfileError(
            f"nie można odczytać konfiguracji Claude {path}: {exc}"
        ) from exc
    return _object(
        _object(root, "Claude config").get("mcpServers", {}), "Claude MCP servers"
    )


def validate_file(
    profile: dict[str, Any], client: str, path: Path, *, allow_missing: bool = False
) -> bool:
    name = _mcp_name(profile)
    servers = _registered_servers(client, path) if path.exists() else {}
    if name not in servers:
        if allow_missing:
            return False
        raise ProfileError(f"brak MCP {name} w {path}")
    validate_entry(profile, client, servers[name])
    return True


def _http_reply(response: http.client.HTTPResponse, request_id: int) -> dict[str, Any]:
    if response.status != 200:
        raise ProfileError(f"HTTP {response.status}")
    media = response.headers.get_content_type()
    if media == "text/event-stream":
        data: list[bytes] = []
        remaining = MAX_HTTP_REPLY
        while remaining > 0 and (line := response.readline(remaining + 1)):
            remaining -= len(line)
            if remaining < 0:
                break
            if line.startswith(b"data:"):
                data.append(line[5:].strip())
            elif not line.strip() and data:
                obj = _object(json.loads(b"\n".join(data)), "MCP reply")
                if obj.get("id") == request_id:
                    return obj
                data.clear()
        raise ProfileError("brak odpowiedzi JSON-RPC w SSE")
    if media != "application/json":
        raise ProfileError(f"nieoczekiwany Content-Type: {media}")
    body = response.read(MAX_HTTP_REPLY + 1)
    if len(body) > MAX_HTTP_REPLY:
        raise ProfileError("odpowiedź MCP jest zbyt duża")
    return _object(json.loads(body), "MCP reply")


def _http_probe(profile: dict[str, Any], timeout: int) -> dict[str, Any]:
    if profile["profile"] != HTTP_PROFILE:
        raise ProfileError("probe-http wymaga profilu brain_vault_http")
    endpoint = urlsplit(profile["endpoint"]["url"])
    connection_type = (
        http.client.HTTPSConnection
        if endpoint.scheme == "https"
        else http.client.HTTPConnection
    )
    assert endpoint.hostname is not None
    headers = {
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    }

    def exchange(
        method: str, params: dict[str, Any], request_id: int | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params:
            payload["params"] = params
        if request_id is not None:
            payload["id"] = request_id
        with closing(
            connection_type(endpoint.hostname, endpoint.port, timeout=timeout)
        ) as connection:
            connection.request("POST", endpoint.path, json.dumps(payload), headers)
            with connection.getresponse() as response:
                if request_id is None:
                    if response.status not in {200, 202, 204}:
                        raise ProfileError(f"{method}: HTTP {response.status}")
                    if response.read(1):
                        raise ProfileError(f"{method}: oczekiwano pustej odpowiedzi")
                    return {}
                reply = _http_reply(response, request_id)
                if (
                    reply.get("jsonrpc") != "2.0"
                    or type(reply.get("id")) is not int
                    or reply["id"] != request_id
                    or "error" in reply
                ):
                    raise ProfileError(f"{method}: niepoprawna odpowiedź JSON-RPC")
                if request_id == 1 and (
                    session := response.getheader("MCP-Session-Id")
                ):
                    headers["MCP-Session-Id"] = session
                return _object(reply.get("result"), f"{method}.result")

    initialized = exchange(
        "initialize",
        {
            "protocolVersion": HTTP_PROTOCOL,
            "capabilities": {},
            "clientInfo": {"name": "brain-memory-doctor", "version": "1"},
        },
        1,
    )
    negotiated = initialized.get("protocolVersion")
    server_info = initialized.get("serverInfo")
    if (
        negotiated not in (HTTP_PROTOCOL, "2025-06-18", "2025-11-25")
        or not isinstance(initialized.get("capabilities"), dict)
        or not isinstance(server_info, dict)
        or not all(
            isinstance(value := server_info.get(key), str) and value.strip()
            for key in ("name", "version")
        )
    ):
        raise ProfileError("initialize: niepoprawny wynik")
    headers["MCP-Protocol-Version"] = negotiated
    exchange("notifications/initialized", {})
    status = exchange("tools/call", {"name": "memory_status", "arguments": {}}, 2)
    content = status.get("content", [])
    structured = status.get("structuredContent", {})
    if status.get("isError", False) is not False or not (
        isinstance(structured, dict)
        and isinstance(content, list)
        and (structured or content)
        and all(
            isinstance(item, dict)
            and item.get("type") == "text"
            and isinstance(value := item.get("text"), str)
            and value.strip()
            for item in content
        )
    ):
        raise ProfileError("memory_status: niepoprawny wynik lub błąd narzędzia")
    return {"status": "ok"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("resolve", "render", "probe-http", "server-name"):
        p = sub.add_parser(name)
        p.add_argument("--config", required=True, type=Path)
        if name == "render":
            p.add_argument("--client", required=True, choices=("codex", "claude"))
        if name == "probe-http":
            p.add_argument("--timeout", required=True, type=int)
    p = sub.add_parser("validate-file")
    p.add_argument("--config", required=True, type=Path)
    p.add_argument("--client", required=True, choices=("codex", "claude"))
    p.add_argument("--file", required=True, type=Path)
    p.add_argument("--allow-missing", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        _, profile = load(args.config)
        if args.command == "resolve":
            result = profile
        elif args.command == "render":
            result = render(profile, args.client)
        elif args.command == "server-name":
            print(_mcp_name(profile))
            return 0
        elif args.command == "probe-http":
            result = _http_probe(profile, args.timeout)
        else:
            found = validate_file(
                profile, args.client, args.file, allow_missing=args.allow_missing
            )
            if not found:
                return 3
            result = {"valid": True, "client": args.client}
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (ProfileError, OSError, ValueError, http.client.HTTPException) as exc:
        print(f"Błąd profilu: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
