#!/usr/bin/env -S python3 -I
"""Run the fixed set of Codex guardian commands admitted by the host rule."""

from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import sys
from typing import NoReturn

SESSION = "plumbrule-guardian-codex"
SESSION_TARGET = f"={SESSION}"
THREAD_OPTION = "@plumbrule-thread"
UUID = re.compile(r"^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
MODEL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]*$")
EFFORT = re.compile(r"^[a-z][a-z0-9-]*$")
QUESTION_HEADER = re.compile(
    r"^plumbrule-guardian/1 (?:hello|ready|question|report|notice) "
    r"from=(?P<sender>[0-9a-fA-F-]{36}) id=[0-9a-f]{16}$"
)
ANSWER_HEADER = re.compile(
    r"^plumbrule-guardian/1 answer "
    r"from=(?P<sender>[0-9a-fA-F-]{36}) re=[0-9a-f]{16}$"
)


class GuardianHostRefusal(Exception):
    """A malformed or unauthorized guardian command."""


def _refuse(reason: str) -> NoReturn:
    raise GuardianHostRefusal(reason)


def _root(value: str) -> str:
    if not os.path.isabs(value):
        _refuse("root must be absolute")
    canonical = os.path.realpath(value)
    if canonical != value:
        _refuse("root must be its canonical path")
    root = Path(value)
    if not root.is_dir():
        _refuse("root is not an existing directory")
    if (
        not (root / "version.txt").is_file()
        or not (root / "references" / "finding_guard.py").is_file()
    ):
        _refuse("root is not a toolkit root")
    return value


def _thread_id(value: str) -> bool:
    return UUID.fullmatch(value) is not None


def _read_thread() -> str:
    result = subprocess.run(
        ["tmux", "show-options", "-v", "-t", f"{SESSION_TARGET}:", THREAD_OPTION],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _child_command(root: str, arguments: list[str]) -> list[str]:
    if not arguments:
        _refuse("missing subcommand")
    command, *values = arguments
    if command == "has-session" and not values:
        return ["tmux", "has-session", "-t", SESSION_TARGET]
    if command == "list-panes" and not values:
        return [
            "tmux",
            "list-panes",
            "-t",
            f"{SESSION_TARGET}:",
            "-F",
            "#{pane_current_command} #{pane_current_path}",
        ]
    if command == "show-thread" and not values:
        return [
            "tmux",
            "show-options",
            "-v",
            "-t",
            f"{SESSION_TARGET}:",
            THREAD_OPTION,
        ]
    if command == "set-thread":
        if len(values) != 1 or not _thread_id(values[0]):
            _refuse("set-thread requires one UUID")
        caller = os.environ.get("CODEX_THREAD_ID", "")
        if not _thread_id(caller) or values[0] != caller:
            _refuse("set-thread id must be the caller's CODEX_THREAD_ID")
        recorded = _read_thread()
        if recorded not in {"", caller}:
            _refuse("set-thread is write-once")
        return [
            "tmux",
            "set-option",
            "-t",
            f"{SESSION_TARGET}:",
            THREAD_OPTION,
            caller,
        ]
    if command == "spawn":
        if len(values) != 9 or values[0] != "--model" or values[2] != "--effort":
            _refuse("spawn arguments do not match the required order")
        if values[4] != "--sandbox" or values[6] != "--approval":
            _refuse("spawn arguments do not match the required order")
        model, effort, sandbox, approval, prompt = (
            values[1],
            values[3],
            values[5],
            values[7],
            values[8],
        )
        if not MODEL.fullmatch(model):
            _refuse("model must be a plain word")
        if not EFFORT.fullmatch(effort):
            _refuse("effort must be a lowercase word")
        if sandbox not in {"read-only", "workspace-write"}:
            _refuse("sandbox must be read-only or workspace-write")
        if approval not in {"on-request", "never"}:
            _refuse("approval must be on-request or never")
        if not prompt or prompt.startswith("-"):
            _refuse("prompt must be non-empty and must not start with -")
        launcher = str(Path(__file__).parent / "codex")
        return [
            "tmux",
            "new-session",
            "-d",
            "-s",
            SESSION,
            "-c",
            root,
            launcher,
            "--model",
            model,
            "-c",
            f"model_reasoning_effort={effort}",
            "--sandbox",
            sandbox,
            "--ask-for-approval",
            approval,
            "--disable",
            "hooks",
            prompt,
        ]
    if command == "rename" and not values:
        return [
            "tmux",
            "send-keys",
            "-t",
            f"{SESSION_TARGET}:",
            f"/rename {SESSION}",
            "Enter",
        ]
    if command == "capture" and not values:
        return ["tmux", "capture-pane", "-p", "-t", f"{SESSION_TARGET}:"]
    if command == "queue":
        if len(values) != 4 or values[0] != "--thread" or values[2] != "--message":
            _refuse("queue requires --thread ID --message TEXT in that order")
        thread, message = values[1], values[3]
        caller = os.environ.get("CODEX_THREAD_ID", "")
        if not _thread_id(thread):
            _refuse("queue thread must be a UUID")
        if not _thread_id(caller):
            _refuse("caller has no valid CODEX_THREAD_ID")
        first_line = message.splitlines()[0] if message.splitlines() else ""
        header = QUESTION_HEADER.fullmatch(first_line) or ANSWER_HEADER.fullmatch(
            first_line
        )
        if not message or header is None or header.group("sender") != caller:
            _refuse("queue message must start with the caller's guardian header")
        recorded = _read_thread()
        if recorded not in {thread, caller}:
            _refuse("queue thread is not the recorded guardian thread")
        return ["codex", "queue", "--thread", thread, "--message", message]
    if command == "gh-login" and not values:
        return ["gh", "api", "user", "--jq", ".login"]
    if command == "gh-owner" and not values:
        return ["gh", "api", "repos/mkoslacz/claude-skills", "--jq", ".owner.login"]
    _refuse(f"unknown or malformed subcommand: {command}")


def run(arguments: list[str]) -> int:
    if any(token == ";" or token.endswith(";") for token in arguments):
        _refuse("semicolon command tokens are refused")
    if len(arguments) < 2 or arguments[0] != "--root":
        _refuse("first two tokens must be --root ROOT")
    root = _root(arguments[1])
    child = _child_command(root, arguments[2:])
    return subprocess.run(child, check=False).returncode


def main(argv: list[str] | None = None) -> int:
    try:
        return run(list(sys.argv[1:] if argv is None else argv))
    except GuardianHostRefusal as error:
        print(f"GUARDIAN_HOST_REFUSED: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"GUARDIAN_HOST_REFUSED: cannot start command: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
