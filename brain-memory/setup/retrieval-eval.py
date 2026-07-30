#!/usr/bin/env python3
"""Read-only retrieval evaluation for Codex's configured ``openclaw_memory`` MCP.

The evaluator deliberately invokes the MCP transport configured in the current
user's ``~/.codex/config.toml``.  It does not reimplement SSH, guess a vault
path, or shell out through a command string.  This makes a green run evidence
for the same client -> MCP -> OpenClaw path that Codex uses.

Only newline-delimited JSON-RPC is used:

* ``initialize`` then ``notifications/initialized``;
* ``memory_status`` to reject a dirty/inconclusive index;
* ``search_memory`` for every fixture query; and
* ``read_memory_source`` for every expected-path hit.

The fixture is intentionally small and explicit.  A required case fails when
fewer than ``min_query_passes`` queries return an acceptable path in the first
20 results *and* the corresponding source contains every ``anchors_all`` term.
A ``known_gap`` case records XFAIL/XPASS but never turns the process red.

Exit status:

* 0 — every required case passed (known gaps may be XFAIL or XPASS);
* 1 — invalid fixture, invalid invocation, or a required retrieval failure;
* 75 — MCP/configuration/network/protocol state is inconclusive (including a
  dirty index), so retrieval quality must not be judged from the run.

No vault path is opened or written by this program.  ``--record`` is opt-in and
writes a compact JSON report only below ``$XDG_STATE_HOME`` (or
``~/.local/state``), outside the vault.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import queue
import subprocess
import tempfile
import threading
import time
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


EXIT_OK = 0
EXIT_FAILED = 1
EXIT_INCONCLUSIVE = 75
EXPECTED_CLIENT = "codex"
EXPECTED_MCP_NAME = "openclaw_memory"
EXPECTED_MAX_RESULTS = 20
SOURCE_READ_END_LINE = 250
DEFAULT_TIMEOUT_SECONDS = 180.0
MAX_ERROR_CHARS = 1_200


class EvaluationError(Exception):
    """Base class for errors that receive a structured JSON report."""


class FixtureError(EvaluationError):
    """The fixture or command-line input cannot be evaluated."""


class InconclusiveError(EvaluationError):
    """The live MCP path cannot provide trustworthy evaluation evidence."""


class DirtyIndexError(InconclusiveError):
    """The index is rebuilding, so result ranking is not yet meaningful."""


class EvalArgumentParser(argparse.ArgumentParser):
    """Keep every non-help CLI failure inside the documented exit-code set."""

    def error(self, message: str) -> None:
        raise FixtureError(message)


@dataclass(frozen=True)
class McpConfig:
    """The configured stdio command, kept separate from evaluation fixture data."""

    config_path: Path
    command: str
    args: tuple[str, ...]
    env: dict[str, str]
    cwd: str | None


def now_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def compact_error(value: object) -> str:
    text = str(value).strip().replace("\x00", " ")
    return text[:MAX_ERROR_CHARS] or value.__class__.__name__


def require_string(value: object, label: str, *, nonempty: bool = True) -> str:
    if not isinstance(value, str):
        raise FixtureError(f"{label} musi być napisem")
    if nonempty and not value.strip():
        raise FixtureError(f"{label} nie może być pusty")
    return value


def require_string_list(value: object, label: str, *, nonempty: bool) -> list[str]:
    if not isinstance(value, list):
        raise FixtureError(f"{label} musi być listą napisów")
    if nonempty and not value:
        raise FixtureError(f"{label} nie może być pustą listą")
    result: list[str] = []
    for index, item in enumerate(value):
        result.append(require_string(item, f"{label}[{index}]"))
    if len(set(result)) != len(result):
        raise FixtureError(f"{label} nie może zawierać duplikatów")
    return result


def load_fixture(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise FixtureError(
            f"nie można odczytać fixture {path}: {compact_error(exc)}"
        ) from exc
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise FixtureError(
            f"fixture {path} nie jest poprawnym JSON: {exc.msg}"
        ) from exc
    if not isinstance(payload, dict):
        raise FixtureError("fixture musi być obiektem JSON")

    required_top_level = {
        "schema_version",
        "client",
        "mcp_name",
        "max_results",
        "cases",
    }
    missing = sorted(required_top_level.difference(payload))
    if missing:
        raise FixtureError(f"fixture: brakuje pól: {', '.join(missing)}")
    if payload["schema_version"] != 1:
        raise FixtureError("fixture.schema_version musi mieć wartość 1")
    if payload["client"] != EXPECTED_CLIENT:
        raise FixtureError(f"fixture.client musi mieć wartość {EXPECTED_CLIENT!r}")
    if payload["mcp_name"] != EXPECTED_MCP_NAME:
        raise FixtureError(f"fixture.mcp_name musi mieć wartość {EXPECTED_MCP_NAME!r}")
    if (
        type(payload["max_results"]) is not int
        or payload["max_results"] != EXPECTED_MAX_RESULTS
    ):
        raise FixtureError(
            f"fixture.max_results musi mieć wartość {EXPECTED_MAX_RESULTS}"
        )
    if not isinstance(payload["cases"], list) or not payload["cases"]:
        raise FixtureError("fixture.cases musi być niepustą listą")

    normalized_cases: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    required_case_fields = {
        "id",
        "kind",
        "status",
        "queries",
        "acceptable_paths",
        "anchors_all",
        "min_query_passes",
        "forbidden_terms",
    }
    for index, raw_case in enumerate(payload["cases"]):
        label = f"fixture.cases[{index}]"
        if not isinstance(raw_case, dict):
            raise FixtureError(f"{label} musi być obiektem")
        missing_case = sorted(required_case_fields.difference(raw_case))
        if missing_case:
            raise FixtureError(f"{label}: brakuje pól: {', '.join(missing_case)}")

        case_id = require_string(raw_case["id"], f"{label}.id")
        if case_id in seen_ids:
            raise FixtureError(f"{label}.id jest zduplikowane: {case_id}")
        seen_ids.add(case_id)
        kind = raw_case["kind"]
        if kind not in {"history", "learning", "decision_why"}:
            raise FixtureError(
                f"{label}.kind musi być history, learning albo decision_why"
            )
        status = raw_case["status"]
        if status not in {"required", "known_gap"}:
            raise FixtureError(f"{label}.status musi być required albo known_gap")
        queries = require_string_list(
            raw_case["queries"], f"{label}.queries", nonempty=True
        )
        acceptable_paths = require_string_list(
            raw_case["acceptable_paths"], f"{label}.acceptable_paths", nonempty=True
        )
        anchors_all = require_string_list(
            raw_case["anchors_all"], f"{label}.anchors_all", nonempty=True
        )
        forbidden_terms = require_string_list(
            raw_case["forbidden_terms"], f"{label}.forbidden_terms", nonempty=False
        )
        min_query_passes = raw_case["min_query_passes"]
        if type(min_query_passes) is not int or not 1 <= min_query_passes <= len(
            queries
        ):
            raise FixtureError(
                f"{label}.min_query_passes musi być liczbą od 1 do liczby queries ({len(queries)})"
            )
        normalized_cases.append(
            {
                "id": case_id,
                "kind": kind,
                "status": status,
                "queries": queries,
                "acceptable_paths": acceptable_paths,
                "anchors_all": anchors_all,
                "min_query_passes": min_query_passes,
                "forbidden_terms": forbidden_terms,
            }
        )

    return {
        "schema_version": 1,
        "client": EXPECTED_CLIENT,
        "mcp_name": EXPECTED_MCP_NAME,
        "max_results": EXPECTED_MAX_RESULTS,
        "cases": normalized_cases,
    }


def codex_config_path() -> Path:
    """Return the current user's actual Codex configuration path.

    There is intentionally no ``--config`` override: a result should describe
    what a live Codex client would use, not a convenient test transport.
    """

    return Path.home() / ".codex" / "config.toml"


def load_mcp_config(mcp_name: str) -> McpConfig:
    config_path = codex_config_path()
    try:
        with config_path.open("rb") as handle:
            document = tomllib.load(handle)
    except FileNotFoundError as exc:
        raise InconclusiveError(
            f"brak rzeczywistego configu Codexa: {config_path}"
        ) from exc
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise InconclusiveError(
            f"nie można odczytać configu Codexa {config_path}: {compact_error(exc)}"
        ) from exc

    servers = document.get("mcp_servers")
    if not isinstance(servers, dict):
        raise InconclusiveError("config Codexa nie zawiera tabeli [mcp_servers]")
    entry = servers.get(mcp_name)
    if not isinstance(entry, dict):
        raise InconclusiveError(f"config Codexa nie zawiera MCP {mcp_name!r}")
    if entry.get("enabled") is False:
        raise InconclusiveError(f"MCP {mcp_name!r} jest wyłączony w configu Codexa")

    command = entry.get("command")
    if not isinstance(command, str) or not command.strip():
        raise InconclusiveError(f"MCP {mcp_name!r} nie ma poprawnego command")
    args_value = entry.get("args", [])
    if not isinstance(args_value, list) or any(
        not isinstance(arg, str) for arg in args_value
    ):
        raise InconclusiveError(
            f"MCP {mcp_name!r} ma niepoprawne args (oczekiwana lista napisów)"
        )

    configured_env = entry.get("env", {})
    if not isinstance(configured_env, dict) or any(
        not isinstance(key, str) or not isinstance(value, str)
        for key, value in configured_env.items()
    ):
        raise InconclusiveError(
            f"MCP {mcp_name!r} ma niepoprawne env (oczekiwany słownik napisów)"
        )
    cwd_value = entry.get("cwd")
    if cwd_value is not None and (
        not isinstance(cwd_value, str) or not cwd_value.strip()
    ):
        raise InconclusiveError(f"MCP {mcp_name!r} ma niepoprawne cwd")

    env = os.environ.copy()
    env.update(configured_env)
    return McpConfig(
        config_path=config_path,
        command=command,
        args=tuple(args_value),
        env=env,
        cwd=cwd_value,
    )


class NewlineJsonRpcClient:
    """Small stdlib-only client for an MCP server using newline JSON-RPC."""

    _EOF = object()

    def __init__(self, config: McpConfig, timeout_seconds: float) -> None:
        self._config = config
        self._timeout_seconds = timeout_seconds
        self._next_id = 1
        self._responses: queue.Queue[bytes | BaseException | object] = queue.Queue()
        self._stderr: list[bytes] = []
        self._stderr_size = 0
        self._process: subprocess.Popen[bytes] | None = None
        self._stdout_thread: threading.Thread | None = None
        self._stderr_thread: threading.Thread | None = None

    @property
    def stderr_text(self) -> str:
        return b"".join(self._stderr).decode("utf-8", errors="replace").strip()

    def __enter__(self) -> NewlineJsonRpcClient:
        command = [self._config.command, *self._config.args]
        try:
            self._process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self._config.cwd,
                env=self._config.env,
                shell=False,
                bufsize=0,
            )
        except (OSError, ValueError) as exc:
            raise InconclusiveError(
                f"nie można uruchomić skonfigurowanego MCP: {compact_error(exc)}"
            ) from exc
        if (
            self._process.stdin is None
            or self._process.stdout is None
            or self._process.stderr is None
        ):
            raise InconclusiveError("nie można otworzyć stdio skonfigurowanego MCP")

        self._stdout_thread = threading.Thread(
            target=self._read_stdout, name="retrieval-eval-stdout", daemon=True
        )
        self._stderr_thread = threading.Thread(
            target=self._read_stderr, name="retrieval-eval-stderr", daemon=True
        )
        self._stdout_thread.start()
        self._stderr_thread.start()
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.close()

    def _read_stdout(self) -> None:
        assert self._process is not None and self._process.stdout is not None
        try:
            while True:
                line = self._process.stdout.readline()
                if not line:
                    self._responses.put(self._EOF)
                    return
                self._responses.put(line)
        except BaseException as exc:  # pragma: no cover - depends on pipe failures
            self._responses.put(exc)

    def _read_stderr(self) -> None:
        assert self._process is not None and self._process.stderr is not None
        try:
            while True:
                chunk = self._process.stderr.read(1024)
                if not chunk:
                    return
                if self._stderr_size < MAX_ERROR_CHARS:
                    remaining = MAX_ERROR_CHARS - self._stderr_size
                    self._stderr.append(chunk[:remaining])
                    self._stderr_size += min(len(chunk), remaining)
        except BaseException:
            # stderr is diagnostic only; a stdout/protocol error remains primary.
            return

    def _process_detail(self) -> str:
        if self._process is None:
            return ""
        code = self._process.poll()
        parts = []
        if code is not None:
            parts.append(f"exit {code}")
        stderr = self.stderr_text
        if stderr:
            parts.append(stderr)
        return "; ".join(parts)

    def _write_message(self, message: dict[str, Any]) -> None:
        if self._process is None or self._process.stdin is None:
            raise InconclusiveError("MCP nie został uruchomiony")
        body = (
            json.dumps(message, ensure_ascii=False, separators=(",", ":")).encode(
                "utf-8"
            )
            + b"\n"
        )
        try:
            self._process.stdin.write(body)
            self._process.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            detail = self._process_detail()
            suffix = f" ({detail})" if detail else ""
            raise InconclusiveError(
                f"MCP zamknął stdin: {compact_error(exc)}{suffix}"
            ) from exc

    def _read_response(self, request_id: int) -> dict[str, Any]:
        try:
            raw = self._responses.get(timeout=self._timeout_seconds)
        except queue.Empty as exc:
            detail = self._process_detail()
            suffix = f" ({detail})" if detail else ""
            raise InconclusiveError(
                f"timeout JSON-RPC po {self._timeout_seconds:g}s dla requestu {request_id}{suffix}"
            ) from exc
        if raw is self._EOF:
            detail = self._process_detail()
            suffix = f" ({detail})" if detail else ""
            raise InconclusiveError(
                f"MCP zamknął stdout przed odpowiedzią {request_id}{suffix}"
            )
        if isinstance(raw, BaseException):
            raise InconclusiveError(
                f"błąd odczytu stdout MCP: {compact_error(raw)}"
            ) from raw
        try:
            decoded = raw.decode("utf-8")
            response = json.loads(decoded)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise InconclusiveError(
                f"MCP nie zwrócił newline JSON-RPC: {compact_error(exc)}"
            ) from exc
        if not isinstance(response, dict) or response.get("jsonrpc") != "2.0":
            raise InconclusiveError("MCP zwrócił niepoprawną odpowiedź JSON-RPC")
        if response.get("id") != request_id:
            raise InconclusiveError(
                f"MCP zwrócił odpowiedź dla innego requestu (oczekiwano {request_id!r})"
            )
        if "error" in response:
            raise InconclusiveError(
                f"błąd JSON-RPC MCP: {compact_error(response['error'])}"
            )
        result = response.get("result")
        if not isinstance(result, dict):
            raise InconclusiveError("MCP nie zwrócił obiektu result")
        return result

    def request(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        request_id = self._next_id
        self._next_id += 1
        self._write_message(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "method": method,
                "params": params,
            }
        )
        return self._read_response(request_id)

    def notify(self, method: str, params: dict[str, Any]) -> None:
        self._write_message({"jsonrpc": "2.0", "method": method, "params": params})

    def initialize(self) -> None:
        result = self.request(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "brain-memory-retrieval-eval", "version": "1"},
            },
        )
        if not isinstance(result.get("protocolVersion"), str):
            raise InconclusiveError("MCP initialize nie zwrócił protocolVersion")
        # This is the MCP-standard name for the initialized notification.  It has
        # no id and therefore deliberately receives no response.
        self.notify("notifications/initialized", {})

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content")
        if not isinstance(content, list):
            raise InconclusiveError(f"{name}: MCP nie zwrócił listy content")
        if result.get("isError") is True:
            text = " ".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict) and isinstance(item.get("text"), str)
            )
            raise InconclusiveError(
                f"{name}: narzędzie MCP zwróciło błąd: {compact_error(text)}"
            )
        for item in content:
            if not isinstance(item, dict) or item.get("type") != "text":
                continue
            text = item.get("text")
            if not isinstance(text, str):
                continue
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                continue
        raise InconclusiveError(
            f"{name}: brak tekstowego JSON payloadu w odpowiedzi MCP"
        )

    def close(self) -> None:
        process = self._process
        if process is None:
            return
        if process.stdin is not None:
            with contextlib.suppress(OSError):
                process.stdin.close()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
        if self._stdout_thread is not None:
            self._stdout_thread.join(timeout=0.2)
        if self._stderr_thread is not None:
            self._stderr_thread.join(timeout=0.2)
        self._process = None


def normalize_path(value: str) -> str:
    path = value.strip().replace("\\", "/")
    if path.startswith("file://"):
        path = path[7:]
    while path.startswith("./"):
        path = path[2:]
    return path.rstrip("/")


def paths_match(actual: str, expected: str) -> bool:
    actual_normalized = normalize_path(actual)
    expected_normalized = normalize_path(expected)
    return (
        actual_normalized == expected_normalized
        or actual_normalized.endswith("/" + expected_normalized)
        or expected_normalized.endswith("/" + actual_normalized)
    )


def inspect_memory_status(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise InconclusiveError("memory_status: payload nie jest obiektem")
    agent = payload.get("agent")
    if not isinstance(agent, str) or not agent:
        raise InconclusiveError("memory_status: brak wybranego agenta indeksu")
    raw_status = payload.get("status")
    if isinstance(raw_status, list):
        entries = [entry for entry in raw_status if isinstance(entry, dict)]
    elif isinstance(raw_status, dict):
        entries = [raw_status]
    else:
        raise InconclusiveError("memory_status: brak statusu indeksu")
    selected = [entry for entry in entries if entry.get("agentId") == agent]
    if not selected and len(entries) == 1:
        selected = entries
    if len(selected) != 1:
        raise InconclusiveError(
            f"memory_status: niejednoznaczny status agenta {agent!r}"
        )
    entry = selected[0]
    status = entry.get("status")
    if not isinstance(status, dict):
        raise InconclusiveError("memory_status: wpis nie zawiera obiektu status")
    dirty = status.get("dirty")
    if dirty is True:
        raise DirtyIndexError(
            f"indeks {agent!r} jest dirty — wynik byłby niereprezentatywny"
        )
    if dirty is not False:
        raise InconclusiveError(f"memory_status: nieznany stan dirty indeksu {agent!r}")

    scan = entry.get("scan")
    issues_count = 0
    if isinstance(scan, dict) and isinstance(scan.get("issues"), list):
        issues_count = len(scan["issues"])
    return {
        "agent": agent,
        "dirty": False,
        "files": status.get("files"),
        "chunks": status.get("chunks"),
        "backend": status.get("backend"),
        "issues_count": issues_count,
    }


def source_from_hit(
    client: NewlineJsonRpcClient,
    hit_path: str,
    cache: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    cache_key = normalize_path(hit_path)
    if cache_key in cache:
        return cache[cache_key]
    payload = client.call_tool(
        "read_memory_source",
        {"path": hit_path, "start_line": 1, "end_line": SOURCE_READ_END_LINE},
    )
    if not isinstance(payload, dict):
        raise InconclusiveError("read_memory_source: payload nie jest obiektem")
    content = payload.get("content")
    if not isinstance(content, str):
        raise InconclusiveError("read_memory_source: brak tekstowego content")
    source = {
        "path": hit_path,
        # Vault sources retain obsidianPath. Final artifact sources are
        # intentionally outside the vault and use an opaque artifactPath.
        "source_path": payload.get("obsidianPath") or payload.get("artifactPath"),
        "start_line": payload.get("startLine"),
        "end_line": payload.get("endLine"),
        "content": content,
    }
    cache[cache_key] = source
    return source


def evaluate_case(
    case: dict[str, Any],
    client: NewlineJsonRpcClient,
    source_cache: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "id": case["id"],
        "kind": case["kind"],
        "expectation": case["status"],
        "min_query_passes": case["min_query_passes"],
        "query_passes": 0,
        "queries": [],
    }
    for query in case["queries"]:
        started = time.monotonic()
        payload = client.call_tool(
            "search_memory", {"query": query, "max_results": EXPECTED_MAX_RESULTS}
        )
        elapsed_ms = round((time.monotonic() - started) * 1000)
        if not isinstance(payload, dict) or not isinstance(
            payload.get("results"), list
        ):
            raise InconclusiveError("search_memory: payload nie zawiera listy results")
        hits = payload["results"][:EXPECTED_MAX_RESULTS]
        query_result: dict[str, Any] = {
            "query": query,
            "top_result_count": len(hits),
            "duration_ms": elapsed_ms,
            "outcome": "miss",
            "matched_paths": [],
        }
        seen_hit_paths: set[str] = set()
        for hit in hits:
            if not isinstance(hit, dict) or not isinstance(hit.get("path"), str):
                continue
            hit_path = hit["path"]
            expected_matches = [
                expected
                for expected in case["acceptable_paths"]
                if paths_match(hit_path, expected)
            ]
            if not expected_matches:
                continue
            normalized_hit_path = normalize_path(hit_path)
            if normalized_hit_path in seen_hit_paths:
                continue
            seen_hit_paths.add(normalized_hit_path)
            query_result["matched_paths"].append(hit_path)
            source = source_from_hit(client, hit_path, source_cache)
            source_path = source.get("source_path")
            if isinstance(source_path, str) and not any(
                paths_match(source_path, expected) for expected in expected_matches
            ):
                query_result.setdefault("read_mismatches", []).append(
                    {"hit_path": hit_path, "source_path": source_path}
                )
                continue
            content = source["content"]
            missing_anchors = [
                anchor for anchor in case["anchors_all"] if anchor not in content
            ]
            content_folded = content.casefold()
            forbidden_found = [
                term
                for term in case["forbidden_terms"]
                if term.casefold() in content_folded
            ]
            attempt = {
                "path": hit_path,
                "read_path": source_path if isinstance(source_path, str) else hit_path,
                "read_start_line": source.get("start_line"),
                "read_end_line": source.get("end_line"),
                "missing_anchors": missing_anchors,
                "forbidden_terms_found": forbidden_found,
            }
            query_result.setdefault("read_attempts", []).append(attempt)
            if not missing_anchors and not forbidden_found:
                query_result["outcome"] = "pass"
                query_result["matched_path"] = hit_path
                result["query_passes"] += 1
                break
            query_result["outcome"] = "anchor_or_forbidden_miss"
        result["queries"].append(query_result)

    passed = result["query_passes"] >= case["min_query_passes"]
    if case["status"] == "required":
        result["outcome"] = "pass" if passed else "fail"
    else:
        result["outcome"] = "xpass" if passed else "xfail"
    return result


def summarize_cases(cases: list[dict[str, Any]]) -> dict[str, int]:
    return {
        "required_total": sum(case["expectation"] == "required" for case in cases),
        "required_passed": sum(
            case["expectation"] == "required" and case["outcome"] == "pass"
            for case in cases
        ),
        "required_failed": sum(
            case["expectation"] == "required" and case["outcome"] == "fail"
            for case in cases
        ),
        "known_gap_total": sum(case["expectation"] == "known_gap" for case in cases),
        "known_gap_xfailed": sum(
            case["expectation"] == "known_gap" and case["outcome"] == "xfail"
            for case in cases
        ),
        "known_gap_xpassed": sum(
            case["expectation"] == "known_gap" and case["outcome"] == "xpass"
            for case in cases
        ),
    }


def state_directory() -> Path:
    configured = os.environ.get("XDG_STATE_HOME")
    base = (
        Path(configured).expanduser()
        if configured
        else Path.home() / ".local" / "state"
    )
    return base / "brain-memory" / "retrieval-eval"


def write_state_report(report: dict[str, Any]) -> Path:
    directory = state_directory()
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    destination = directory / f"{stamp}-{os.getpid()}.json"
    try:
        directory.mkdir(parents=True, exist_ok=True)
        with contextlib.suppress(OSError):
            directory.chmod(0o700)
        payload = (
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        ).encode("utf-8")
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=directory,
            prefix=".retrieval-eval-",
            suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary.write(payload)
            temporary.flush()
            os.fsync(temporary.fileno())
            temporary_path = Path(temporary.name)
        temporary_path.chmod(0o600)
        os.replace(temporary_path, destination)
        return destination
    except OSError as exc:
        raise EvaluationError(
            f"nie można zapisać raportu --record w {directory}: {compact_error(exc)}"
        ) from exc


def build_parser() -> EvalArgumentParser:
    parser = EvalArgumentParser(
        description="Read-only eval jakości retrievalu przez rzeczywisty MCP Codexa.",
        epilog=(
            "Fixture: schema_version=1, client=codex, mcp_name=openclaw_memory, max_results=20; "
            "cases zawierają id, kind, status, queries, acceptable_paths, anchors_all, "
            "min_query_passes i forbidden_terms."
        ),
    )
    parser.add_argument(
        "--fixture", required=True, type=Path, help="ścieżka do JSON fixture'u"
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help=f"timeout pojedynczej odpowiedzi JSON-RPC (domyślnie: {DEFAULT_TIMEOUT_SECONDS:g})",
    )
    parser.add_argument(
        "--record",
        action="store_true",
        help="zapisz lokalny raport tylko do $XDG_STATE_HOME/brain-memory/retrieval-eval/",
    )
    return parser


def validate_timeout(value: float) -> float:
    if not 5 <= value <= 600:
        raise FixtureError("--timeout-seconds musi być liczbą od 5 do 600")
    return value


def run(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    timeout_seconds = validate_timeout(args.timeout_seconds)
    report: dict[str, Any] = {
        "report_schema_version": 1,
        "tool": "brain-memory-retrieval-eval",
        "generated_at": now_utc(),
        "mode": "read_only",
        "fixture": str(args.fixture),
        "cases": [],
    }
    fixture = load_fixture(args.fixture)
    report["mcp_name"] = fixture["mcp_name"]
    report["max_results"] = fixture["max_results"]
    config = load_mcp_config(fixture["mcp_name"])
    report["codex_config"] = str(config.config_path)
    # Do not expose args: MCP config can contain environment-specific data.
    report["mcp_command"] = Path(config.command).name or config.command

    source_cache: dict[str, dict[str, Any]] = {}
    with NewlineJsonRpcClient(config, timeout_seconds) as client:
        client.initialize()
        report["index"] = inspect_memory_status(client.call_tool("memory_status", {}))
        for case in fixture["cases"]:
            report["cases"].append(evaluate_case(case, client, source_cache))

    report["summary"] = summarize_cases(report["cases"])
    required_failed = report["summary"]["required_failed"]
    report["outcome"] = "pass" if required_failed == 0 else "fail"
    return report, EXIT_OK if required_failed == 0 else EXIT_FAILED


def emit(report: dict[str, Any], exit_code: int, record: bool) -> int:
    report["exit_code"] = exit_code
    if record:
        try:
            destination = write_state_report(report)
        except EvaluationError as exc:
            report["record_error"] = compact_error(exc)
            if exit_code == EXIT_OK:
                exit_code = EXIT_FAILED
                report["exit_code"] = exit_code
        else:
            report["record_path"] = str(destination)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return exit_code


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
    except FixtureError as exc:
        return emit(
            {
                "report_schema_version": 1,
                "tool": "brain-memory-retrieval-eval",
                "generated_at": now_utc(),
                "outcome": "invalid",
                "error": {"kind": "input", "message": compact_error(exc)},
            },
            EXIT_FAILED,
            False,
        )
    try:
        report, exit_code = run(args)
    except FixtureError as exc:
        report = {
            "report_schema_version": 1,
            "tool": "brain-memory-retrieval-eval",
            "generated_at": now_utc(),
            "mode": "read_only",
            "fixture": str(args.fixture),
            "outcome": "invalid",
            "error": {"kind": "fixture", "message": compact_error(exc)},
        }
        exit_code = EXIT_FAILED
    except DirtyIndexError as exc:
        report = {
            "report_schema_version": 1,
            "tool": "brain-memory-retrieval-eval",
            "generated_at": now_utc(),
            "mode": "read_only",
            "fixture": str(args.fixture),
            "outcome": "inconclusive",
            "error": {"kind": "dirty_index", "message": compact_error(exc)},
        }
        exit_code = EXIT_INCONCLUSIVE
    except InconclusiveError as exc:
        report = {
            "report_schema_version": 1,
            "tool": "brain-memory-retrieval-eval",
            "generated_at": now_utc(),
            "mode": "read_only",
            "fixture": str(args.fixture),
            "outcome": "inconclusive",
            "error": {"kind": "mcp", "message": compact_error(exc)},
        }
        exit_code = EXIT_INCONCLUSIVE
    except Exception as exc:  # pragma: no cover - defensive final boundary
        report = {
            "report_schema_version": 1,
            "tool": "brain-memory-retrieval-eval",
            "generated_at": now_utc(),
            "mode": "read_only",
            "fixture": str(args.fixture),
            "outcome": "error",
            "error": {"kind": "internal", "message": compact_error(exc)},
        }
        exit_code = EXIT_FAILED
    return emit(report, exit_code, args.record)


if __name__ == "__main__":
    raise SystemExit(main())
