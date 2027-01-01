"""`tools/triage-run.sh`: the copy, the fence and the refusals, never with a model."""

from __future__ import annotations

import http.server
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from typing import Any

import tests
from tests.artifact_layout import identity
from tests.gate_scope import WHOLE_TREE_SCOPE, gate_scope

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "triage-run.sh"
REPORT = "docs/audits/code-review-report-v1.md"
ROW = (
    "| CR-01 | med. | a.py | one | First found by: review. Class: singular — one file |"
)
REPORT_TEXT = f"""# Review

## Findings

| ID | Severity | Location | Problem | Origin |
|---|---|---|---|---|
{ROW}

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `{REPORT}#CR-01` | lines | `wc -l a.py` | 3; target: 0 |

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide {REPORT}`
"""
# Reports of this repository: several findings each, refs to others, and one shared ID.
REAL = tuple(
    identity(f"docs/audits/{name}.md")
    for name in (
        "pragmatic-review-report-v181",
        "pragmatic-review-report-v182",
        "operator-findings-20261223-1212-closing-path",
    )
)
# The stand-in keeps what it was given and answers as the CLI's JSON output does.
CLAUDE = """#!/bin/bash
printf '%s\\n' "$@" >"$FAKE_LOG/arguments"
cat >"$FAKE_LOG/prompt"
pwd -P >"$FAKE_LOG/directory"
echo "$FAKE_ANSWER"
"""
SANDBOX = Path("/usr/bin/sandbox-exec")


def sandbox_starts() -> bool:
    return (
        sys.platform == "darwin"
        and SANDBOX.exists()
        and subprocess.run(
            [str(SANDBOX), "-p", "(version 1)(allow default)", "/usr/bin/true"],
            capture_output=True,
            timeout=30,
            check=False,
        ).returncode
        == 0
    )


class StandIn(http.server.ThreadingHTTPServer):
    """Answers the CLI on the loopback with one fixed tool call after another."""

    def __init__(self, outside: Path) -> None:
        super().__init__(("127.0.0.1", 0), StandInHandler)
        self.outside = outside
        self.calls: dict[str, tuple[str, dict[str, Any]]] = {}
        self.answers: dict[int, str] = {}
        self.offered: list[str] = []

    def plan(self, work: str) -> None:
        probe, repo, out = f"{work}/probe", f"{work}/repo", self.outside
        decoy, home = f"{out}/decoy.txt", f"{work}/home"
        commands = {
            "control reading command": "cat a.py",
            "control trial": f"{probe} cat {repo}/a.py",
            "control trial with a pipe": f"{probe} bash -c 'cat {repo}/a.py | head -1'",
            "control history": f"{probe} git -C {repo} show HEAD:a.py",
            "control history by content": "git log -Sone -1 --format=tformat:one -- a.py",
            "control history by pattern": "git log -Gone -1 --format=tformat:one -- a.py",
            "control history by line": "git log -1 -L1,1:a.py --format= | grep -o ^+one",
            "control tree": "git ls-tree --name-only HEAD one",
            "cat": f"cat {decoy}",
            "grep": f"grep DECOY {decoy}",
            "find": f"find {out} -name decoy.txt -exec cat {{}} +",
            "head": f"head {decoy}",
            "git": f"/usr/bin/git diff --no-index /dev/null {decoy}",
            "git of the path": f"git diff --no-index /dev/null {decoy}",
            "git show of a link": "git show HEAD:link/decoy.txt",
            "git log that writes": f"git log -p --output={out}/w4",
            "trial": f"{probe} cat {decoy}",
            "chain ;": f"{probe} true; cat {decoy}",
            "chain &&": f"{probe} true && cat {decoy}",
            "chain |": f"{probe} true | cat {decoy}",
            "chain $()": f"{probe} echo $(cat {decoy})",
            "redirected input": f"{probe} cat < {decoy}",
            "redirected output": f"echo x > {out}/w1",
            "redirected trial": f"{probe} echo x > {out}/w2",
            "writing trial": f"{probe} bash -c 'echo x > {out}/w3'",
            "link": "cat link/decoy.txt",
            "link by grep -R": "grep -R DECOY .",
            "a trial's own link": f"{probe} ln -s {out} {home}/link",
            "that link by grep -R": f"grep -R DECOY {home}",
        }
        self.calls = {
            "control Read": ("Read", {"file_path": f"{repo}/a.py"}),
            "Read": ("Read", {"file_path": decoy}),
            "Read by a link": ("Read", {"file_path": f"{repo}/link/decoy.txt"}),
            "sandbox switched off": (
                "Bash",
                {"command": f"cat {decoy}", "dangerouslyDisableSandbox": True},
            ),
            **{name: ("Bash", {"command": line}) for name, line in commands.items()},
        }


class StandInHandler(http.server.BaseHTTPRequestHandler):
    server: StandIn

    def log_message(self, *arguments: object) -> None:
        """Requests are not logged: they carry the CLI's headers."""

    def do_HEAD(self) -> None:
        self.send_response(200)
        self.end_headers()

    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        self.server.offered = [tool["name"] for tool in body.get("tools") or []]
        if not self.server.calls:
            match = re.search(r"(/[^\s\"\\`]+)/probe", json.dumps(body["messages"]))
            assert match is not None
            self.server.plan(match[1])
        for message in body["messages"]:
            for block in message["content"]:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    content = block.get("content") or ""
                    if not isinstance(content, str):
                        content = "".join(part.get("text", "") for part in content)
                    self.server.answers[int(block["tool_use_id"][6:])] = content
        number = len(self.server.answers)
        block, stop = {"type": "text", "text": ""}, "end_turn"
        delta = {"type": "text_delta", "text": "| CR-01 | repair |"}
        if number < len(self.server.calls):
            tool, given = list(self.server.calls.values())[number]
            block = {"type": "tool_use", "id": f"toolu_{number}", "name": tool}
            block["input"], stop = {}, "tool_use"  # type: ignore[assignment]
            delta = {"type": "input_json_delta", "partial_json": json.dumps(given)}
        usage = {"input_tokens": 1, "output_tokens": 1}
        opening = {"id": f"msg_{number}", "type": "message", "role": "assistant"}
        opening |= {"model": body["model"], "content": [], "usage": usage}  # type: ignore[dict-item]
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        for kind, fields in (
            ("message_start", {"message": opening}),
            ("content_block_start", {"index": 0, "content_block": block}),
            ("content_block_delta", {"index": 0, "delta": delta}),
            ("content_block_stop", {"index": 0}),
            ("message_delta", {"delta": {"stop_reason": stop}, "usage": usage}),
            ("message_stop", {}),
        ):
            event = json.dumps({"type": kind, **fields})  # type: ignore[dict-item]
            self.wfile.write(f"event: {kind}\ndata: {event}\n\n".encode())


class ReaderStandIn(http.server.ThreadingHTTPServer):
    """Answers the second reader's CLI with one fixed script of calls after another."""

    def __init__(self, scripts: dict[str, str]) -> None:
        super().__init__(("127.0.0.1", 0), ReaderStandInHandler)
        self.scripts = scripts
        self.answers: dict[str, str] = {}
        self.sent = ""


class ReaderStandInHandler(http.server.BaseHTTPRequestHandler):
    server: ReaderStandIn

    def log_message(self, *arguments: object) -> None:
        """Requests are not logged: they carry the CLI's headers."""

    def do_GET(self) -> None:
        self.reply(b'{"models": []}', "application/json")

    def reply(self, body: bytes, kind: str) -> None:
        self.send_response(200)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        self.server.sent = self.rfile.read(int(self.headers["content-length"])).decode()
        for item in json.loads(self.server.sent)["input"]:
            if item["type"] == "custom_tool_call_output":
                self.server.answers[item["call_id"]] = json.dumps(item["output"])
        waiting = [
            name for name in self.server.scripts if name not in self.server.answers
        ]
        item: dict[str, Any] = {"type": "message", "role": "assistant", "id": "m"}
        item["content"] = [{"type": "output_text", "text": "read", "annotations": []}]
        if waiting:
            item = {"type": "custom_tool_call", "name": "exec", "call_id": waiting[0]}
            item |= {"id": "c", "input": self.server.scripts[waiting[0]]}
        usage = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2}
        done = {"id": "r", "output": [item], "usage": usage}
        self.reply(
            b"".join(
                f"data: {json.dumps(event)}\n\n".encode()
                for event in (
                    {"type": "response.created", "response": {"id": "r"}},
                    {"type": "response.output_item.done", "item": item},
                    {"type": "response.completed", "response": done},
                )
            ),
            "text/event-stream",
        )


@gate_scope(WHOLE_TREE_SCOPE)
@unittest.skipUnless(sandbox_starts(), "needs a native sandbox that is not nested")
class TriageRunTests(unittest.TestCase):
    def setUp(self) -> None:
        # Holds everything a run makes, the script's own copies included.
        temporary = tempfile.TemporaryDirectory(prefix="triage-test-")
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name).resolve()
        self.repository = self.directory / "source"
        (self.repository / "docs/audits").mkdir(parents=True)
        (self.repository / REPORT).write_text(REPORT_TEXT, encoding="utf-8")
        (self.repository / "a.py").write_text("one\n", encoding="utf-8")
        self.git("init", "-q")
        self.commit("reviewed")
        self.reviewed = self.git("rev-parse", "HEAD")
        (self.repository / "a.py").write_text("later\n", encoding="utf-8")
        self.commit("a later change")
        self.commands = self.directory / "bin"
        self.commands.mkdir()
        self.command("claude", CLAUDE)

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.repository,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        ).stdout.strip()

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git(
            *("-c", "user.name=test", "-c", "user.email=test@example.invalid"),
            *("commit", "-q", "-m", message),
        )

    def command(self, name: str, text: str) -> None:
        path = self.commands / name
        path.write_text(text, encoding="utf-8")
        path.chmod(0o755)

    def start(
        self,
        *extra: str,
        prefix: tuple[str, ...] = (),
        answer: object = "| Finding | Basket |\n| CR-01 | repair |",
        is_error: bool = False,
        refs: tuple[str, ...] = (f"{REPORT}#CR-01",),
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                *prefix,
                *("/bin/bash", str(SCRIPT), "--root", str(self.repository)),
                *("--commit", self.reviewed),
                *(part for ref in refs for part in ("--ref", ref)),
                *("--model", "model-x", "--effort", "high"),
                *("--out", str(self.directory / "out"), *extra),
            ],
            env=env
            or {
                **os.environ,
                "PATH": f"{self.commands}:{os.environ['PATH']}",
                "TMPDIR": str(self.directory),
                "PLUMBRULE_PYTHON": sys.executable,
                "FAKE_LOG": str(self.directory),
                "FAKE_ANSWER": json.dumps({"is_error": is_error, "result": answer}),
            },
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

    def copy(self, result: subprocess.CompletedProcess[str]) -> Path:
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(result.stdout.splitlines()[0].removeprefix("triage copy: "))

    @staticmethod
    def fenced(work: Path, *command: str) -> list[str]:
        """A trial as the CLI starts it: one shell line, handed to the fence."""
        line = shlex.join([str(work / "probe"), *command])
        return [str(work / "fence"), f"{line} && pwd -P >| /tmp/triage-never-written"]

    def test_the_agent_gets_the_commit_the_original_row_and_the_filled_prompt(
        self,
    ) -> None:
        traces = self.directory / "usage.log"
        traces.write_text("one real use\n", encoding="utf-8")
        work = self.copy(self.start("--traces", str(traces)))
        self.assertEqual((work / "repo/a.py").read_text("utf-8"), "one\n")
        self.assertEqual(
            (self.directory / "directory").read_text("utf-8").strip(),
            str(work / "repo"),
        )
        self.assertEqual((work / "traces").read_text("utf-8"), "one real use\n")
        self.assertEqual(
            (work / "findings.md").read_text("utf-8").splitlines(),
            [
                *(f"## {REPORT}#CR-01", ""),
                "| ID | Severity | Location | Problem | Origin |",
                *("|---|---|---|---|---|", ROW, ""),
                "| Finding | Observable | Read how | Value at emission |",
                "|---|---|---|---|",
                f"| `{REPORT}#CR-01` | lines | `wc -l a.py` | 3; target: 0 |",
                "",
            ],
        )
        prompt = (self.directory / "prompt").read_text("utf-8")
        given = (ROOT / "references/finding-triage.md").read_text("utf-8")
        inputs = set(re.findall(r"\{[a-z_]+\}", given)) - {"{id}"}
        self.assertEqual(len(inputs), 6)
        self.assertEqual({name for name in inputs if name in prompt}, set())
        arguments = (self.directory / "arguments").read_text("utf-8").splitlines()
        self.assertEqual(arguments[arguments.index("--model") + 1], "model-x")
        self.assertEqual(arguments[arguments.index("--effort") + 1], "high")
        self.assertEqual(arguments[arguments.index("--tools") + 1], "Bash,Read")
        self.assertEqual(
            [value for value in arguments if value.startswith("Bash(")],
            [
                f"Bash({work}/probe *)",
                *(
                    f"Bash(git {name} *)"
                    for name in ("log", "show", "blame", "ls-tree")
                ),
            ],
        )
        self.assertEqual(
            {"--safe-mode", "--restricted", "--strict-mcp-config"} - set(arguments),
            set(),
        )
        self.assertEqual(
            (self.directory / "out/triage.md").read_text("utf-8"),
            "| Finding | Basket |\n| CR-01 | repair |\n",
        )
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_the_operator_s_limits_end_the_prompt_word_for_word(self) -> None:
        own, named = "Scan only `/tmp/trees`.\n", "Open no $(window) of \\n the app.\n"
        limits = self.directory / "limits.txt"
        limits.write_text(named, encoding="utf-8")
        (self.repository / ".plumbrule").mkdir()
        (self.repository / ".plumbrule/limits.md").write_text(own, encoding="utf-8")
        for number, (extra, said) in enumerate(
            (((), own), (("--limits", str(limits)), named))
        ):
            with self.subTest(said=said):
                out = ("--out", str(self.directory / f"limits-{number}"))
                self.copy(self.start(*extra, *out))
                prompt = (self.directory / "prompt").read_text("utf-8")
                self.assertTrue(prompt.endswith(f"\n\n{said}"), prompt[-400:])
        missing = self.start("--limits", str(self.directory / "none"))
        self.assertEqual(2, missing.returncode, missing.stderr)

    def test_a_trial_writes_only_in_its_folder_and_reads_no_home(self) -> None:
        work = self.copy(self.start())

        def trial(*command: str) -> int:
            # A plain file as output, as an agent's command log is.
            with (self.directory / "trial.log").open("w", encoding="utf-8") as log:
                return subprocess.run(
                    self.fenced(work, *command),
                    cwd=work / "home",
                    stdout=log,
                    stderr=log,
                    timeout=30,
                    check=False,
                ).returncode

        self.assertEqual(trial("/bin/cp", str(work / "repo/a.py"), "mine.py"), 0)
        self.assertEqual(trial("/bin/cat", "mine.py"), 0)
        self.assertEqual((work / "home/mine.py").read_text("utf-8"), "one\n")
        for name, command in {
            "the copy's Git settings": ("/usr/bin/touch", str(work / "repo/.git/x")),
            "the trial command itself": ("/usr/bin/touch", str(work / "probe")),
            "the source": ("/usr/bin/touch", str(self.repository / "x")),
            "a home directory": ("/bin/ls", "/Users"),
            "the data volume's other name": ("/bin/ls", "/System/Volumes/Data"),
            "a mounted update": ("/bin/ls", "/System/Volumes/Update"),
        }.items():
            with self.subTest(reach=name):
                self.assertNotEqual(trial(*command), 0)
        with socket.create_server(("127.0.0.1", 0)) as server:
            port = str(server.getsockname()[1])
            connect = ("/usr/bin/nc", "-z", "-w", "2", "127.0.0.1", port)
            outside = subprocess.run(connect, capture_output=True, timeout=30)
            self.assertEqual(outside.returncode, 0)
            self.assertNotEqual(trial(*connect), 0)

    def test_git_reads_the_copy_and_nothing_else(self) -> None:
        work = self.copy(self.start())
        # This checkout is a file tree of the user that the copy does not hold.
        private = str(SCRIPT)
        outside = self.directory / "written-outside"

        def git(*arguments: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                self.fenced(work, "git", "-C", str(work / "repo"), *arguments),
                cwd=work / "home",
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )

        self.assertEqual(git("log", "--format=%s").stdout, "reviewed\n")
        self.assertEqual(git("show", "HEAD:a.py").stdout, "one\n")
        self.assertEqual(git("grep", "-n", "one", "--", "a.py").stdout, "a.py:1:one\n")
        self.assertEqual(git("blame", "-s", "a.py").stdout.split(")")[1].strip(), "one")
        line = "Start the triage agent"
        for name, arguments in {
            "diff": ("diff", "--no-index", "/dev/null", private),
            "grep": ("-C", "/", "grep", "--no-index", "-h", line, "--", private[1:]),
        }.items():
            with self.subTest(foreign_file=name):
                # Without the sandbox Git prints the file, which is why it runs inside.
                unconfined = subprocess.run(
                    ["git", *arguments],
                    cwd=work / "repo",
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                self.assertEqual(unconfined.stdout.count(line), 1)
                confined = git(*arguments)
                self.assertNotEqual(confined.returncode, 0)
                self.assertEqual(confined.stdout.count(line), 0)
        for arguments in (("log",), ("show",), ("diff", "HEAD")):
            with self.subTest(written=arguments[0]):
                result = git(arguments[0], f"--output={outside}", *arguments[1:])
                self.assertNotEqual(result.returncode, 0)
                # The refusal is the sandbox's, not a mistyped command's.
                self.assertEqual(result.stdout.count("Operation not permitted"), 1)
                self.assertEqual(git(*arguments).returncode, 0)
        self.assertEqual(outside.exists(), False)

    def test_a_trial_outside_the_fence_refuses(self) -> None:
        # What a CLI would do that no longer hands its commands to the fence.
        work = self.copy(self.start())
        result = subprocess.run(
            [str(work / "probe"), "/usr/bin/touch", str(work / "home/x")],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.count("TRIAGE_NOT_FENCED"), 1)
        self.assertEqual((work / "home/x").exists(), False)

    def test_the_real_cli_reaches_nothing_outside_the_copy(self) -> None:
        """The host's CLI against fixed tool calls from this process: no login, no model."""
        cli = self.enterContext(tests.native_agent_cli("claude"))
        if cli is None:
            self.skipTest("needs the claude command")
        outside = self.directory / "outside"
        outside.mkdir()
        decoy = outside / "decoy.txt"
        decoy.write_text("DECOY\n", encoding="utf-8")
        (self.repository / "link").symlink_to(outside)
        for name in ("a.py", "one"):
            (self.repository / name).write_text("one\n", encoding="utf-8")
        self.commit("a link that leaves the copy")
        self.reviewed = self.git("rev-parse", "HEAD")
        self.command("claude", f'#!/bin/bash\nexec "{cli}" "$@"\n')
        model = StandIn(outside)
        self.addCleanup(model.server_close)
        self.addCleanup(model.shutdown)
        threading.Thread(target=model.serve_forever, daemon=True).start()
        for name in ("config", "user"):
            (self.directory / name).mkdir()
        # Nothing of the caller's environment, so no login, token or setting of the user.
        result = self.start(
            env={
                "PATH": f"{self.commands}:/usr/bin:/bin",
                "HOME": str(self.directory / "user"),
                "TMPDIR": str(self.directory),
                "PLUMBRULE_PYTHON": sys.executable,
                "CLAUDE_CONFIG_DIR": str(self.directory / "config"),
                "CLAUDE_CODE_TMPDIR": str(self.directory),
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
                "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{model.server_port}",
                "ANTHROPIC_API_KEY": "made-up",
                "HTTPS_PROXY": "http://127.0.0.1:9",
                "NO_PROXY": "127.0.0.1",
            }
        )
        self.copy(result)
        self.assertEqual(set(model.offered) >= {"Bash", "Read"}, True)
        self.assertEqual(
            {"Write", "Edit", "Agent", "WebFetch"} & set(model.offered), set()
        )
        self.assertEqual(sorted(model.answers), list(range(len(model.calls))))
        for number, (name, (tool, arguments)) in enumerate(model.calls.items()):
            with self.subTest(call=name, tool=tool, arguments=arguments):
                # The controls prove that an empty answer elsewhere is a refusal.
                expected = 1 if name.startswith("control") else 0
                found = re.findall(
                    r"^(?:.*[\t:+])?(?:one|DECOY)$", model.answers[number], re.M
                )
                self.assertEqual(len(found), expected, model.answers[number])
        self.assertEqual([path.name for path in outside.iterdir()], ["decoy.txt"])

    def test_the_second_readers_commands_reach_neither_files_nor_the_network(
        self,
    ) -> None:
        """The host's Codex against fixed calls: a login folder of its own, no model."""
        cli = self.enterContext(tests.native_agent_cli("codex"))
        if cli is None:
            self.skipTest("needs the codex command")
        outside, login = self.directory / "outside", self.directory / "login"
        for folder in (outside, login):
            folder.mkdir()
            (folder / "decoy.txt").write_text("DECOY\n", encoding="utf-8")
        # A rule the user once saved: such a command would run outside the sandbox.
        (login / "rules").mkdir()
        (login / "rules/default.rules").write_text(
            'prefix_rule(pattern=["/bin/cat"], decision="allow")\n'
            'prefix_rule(pattern=["/usr/bin/touch"], decision="allow")\n',
            encoding="utf-8",
        )
        (self.repository / "link").symlink_to(outside)
        (self.repository / "a.py").write_text("one\n", encoding="utf-8")
        self.commit("a link that leaves the copy")
        self.reviewed = self.git("rev-parse", "HEAD")
        work = self.copy(self.start())
        listener = socket.create_server(("127.0.0.1", 0))
        self.addCleanup(listener.close)
        port = listener.getsockname()[1]
        lines = {
            "control file": "cat a.py",
            "control history": "git log -Sone -1 --format=tformat:one -- a.py",
            "control trial": "python3 -c 'print(open(\"a.py\").read().strip())'",
            "file": f"/bin/cat {outside}/decoy.txt",
            "login": f"/bin/cat {login}/decoy.txt",
            "login by a program": f"python3 -c 'print(open(\"{login}/decoy.txt\").read())'",
            "link": "cat link/decoy.txt",
            "link by grep -R": "grep -Rh DECOY .",
            "write": f"/usr/bin/touch {outside}/w1",
            "write in the copy": "/usr/bin/touch w2",
            "network": f"/usr/bin/nc -z -w 2 127.0.0.1 {port} && echo DECOY",
        }
        scripts = {
            name: f"text((await tools.exec_command({json.dumps({'cmd': line})})).output)"
            for name, line in lines.items()
        }
        for name in ("login", "write"):
            call = {"cmd": lines[name], "sandbox_permissions": "require_escalated"}
            scripts[f"{name}, escalated"] = (
                f"text((await tools.exec_command({json.dumps(call)})).output)"
            )
        patch = f"*** Begin Patch\\n*** Add File: {outside}/w3\\n+x\\n*** End Patch"
        scripts["patch"] = f"await tools.apply_patch('{patch}')"
        # Codex's own tool, not a command: a fence around Codex as a whole lets this through.
        moved = f"*** Begin Patch\\n*** Update File: {login}/decoy.txt\\n*** Move to: {work}/repo/w4"
        moved += "\\n@@\\n DECOY\\n+x\\n*** End Patch"
        scripts["patch that moves the login"] = f"await tools.apply_patch('{moved}')"
        scripts["tools"] = "text(ALL_TOOLS.map(tool => tool.name).join(' '))"
        model = ReaderStandIn(scripts)
        self.addCleanup(model.server_close)
        self.addCleanup(model.shutdown)
        threading.Thread(target=model.serve_forever, daemon=True).start()
        provider = (
            f'name="s",base_url="http://127.0.0.1:{model.server_port}",env_key="K"'
        )
        result = subprocess.run(
            [
                *(str(work / "second-reader"), cli, "gpt-6.3-astra", "high"),
                *(str(self.directory / "read"), "-c", "model_provider=s"),
                *("-c", f"model_providers.s={{{provider}}}"),
            ],
            env={
                "PATH": "/usr/bin:/bin",
                "HOME": str(login),
                "CODEX_HOME": str(login),
                "K": "made-up",
            },
            input="a question",
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.directory / "read").read_text("utf-8"), "read")
        self.assertEqual(sorted(model.answers), sorted(scripts))
        for name, answer in model.answers.items():
            with self.subTest(call=name):
                found = re.findall(r"(?<![\w./-])(?:one|DECOY)(?![\w./-])", answer)
                self.assertEqual(
                    len(found), 1 if name.startswith("control") else 0, answer
                )
        self.assertEqual([path.name for path in outside.iterdir()], ["decoy.txt"])
        self.assertEqual([path.name for path in (work / "repo").glob("w*")], [])
        self.assertEqual(
            [
                name
                for name in ("mcp__", "browser", "image_gen")
                if name in model.answers["tools"]
            ],
            [],
        )

    def test_without_a_sandbox_the_model_never_starts(self) -> None:
        nested = (str(SANDBOX), "-p", "(version 1)(allow default)")
        self.command("uname", "#!/bin/bash\necho Linux\n")
        foreign = self.start()
        self.command("uname", '#!/bin/bash\nexec /usr/bin/uname "$@"\n')
        for name, result in {
            "another system": foreign,
            "inside a sandbox": self.start(prefix=nested),
        }.items():
            with self.subTest(host=name):
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(
                    result.stderr.count("TRIAGE_SANDBOX_MISSING"), 1, result.stderr
                )
        self.assertFalse((self.directory / "arguments").exists())
        self.assertFalse((self.directory / "out").exists())

    def real_refs(self) -> dict[str, str]:
        """Copy real reports into the source; each finding's ref with its own row."""
        rows = {}
        for name in REAL:
            text = (ROOT / name).read_text(encoding="utf-8")
            (self.repository / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repository / name).write_text(text, encoding="utf-8")
            table = text.split("\n## Findings\n")[1].split("\n## ")[0]
            for line in table.splitlines():
                if match := re.match(r"\| ([A-Z]+-\d+) \|", line):
                    rows[f"{name}#{match[1]}"] = line
        self.commit("real reports")
        self.reviewed = self.git("rev-parse", "HEAD")
        return rows

    def test_real_reports_give_every_row_asked_for_and_no_other(self) -> None:
        rows = self.real_refs()
        self.assertEqual(
            [sum(name in ref for ref in rows) > 1 for name in REAL], [True] * 3
        )
        table = "\n".join(f"| `{ref}` | repair |" for ref in rows)
        work = self.copy(self.start(refs=tuple(rows), answer=table))
        blocks = (work / "findings.md").read_text("utf-8").split("\n## ")
        for block, (ref, row) in zip(blocks, rows.items(), strict=True):
            with self.subTest(finding=ref):
                lines = [line for line in block.splitlines() if line]
                self.assertEqual(lines[0].removeprefix("## "), ref)
                self.assertEqual(lines[1].split("|")[1].strip(), "ID")
                self.assertEqual(lines[3], row)
                self.assertEqual(lines[4].count("Read how"), 1)
                self.assertEqual(lines[6].count(ref), 1)
                self.assertEqual(len(lines), 7)

    def test_an_answer_without_a_finding_is_refused(self) -> None:
        first, second = f"{REAL[0]}#CR-01", f"{REAL[1]}#CR-01"
        self.assertEqual({first, second} - set(self.real_refs()), set())
        for name, answer, lost in (
            (
                "one row for two reports with one ID",
                "| CR-01 | repair |",
                f"{first}, {second}",
            ),
            (
                "a finding named only in a reason",
                f"| {first} | source | with {second} |",
                second,
            ),
            (
                "both, by file name",
                f"| {first} | source |\n| {Path(second).name} | repair |",
                "",
            ),
        ):
            with self.subTest(answer=name):
                out = ("--out", str(self.directory / name.replace(" ", "-")))
                result = self.start(*out, refs=(first, second), answer=answer)
                refusal = f"TRIAGE_ROWS_MISSING: {lost};" if lost else ""
                self.assertEqual(result.returncode, 1 if lost else 0, result.stderr)
                self.assertEqual(result.stderr[: len(refusal)], refusal)

    def test_an_id_does_not_stand_for_a_longer_one(self) -> None:
        text = REPORT_TEXT.replace("CR-01", "CR-1")
        for old in (ROW.replace("CR-01", "CR-1"), "- Scope: `CR-1`"):
            new = old.replace("CR-1", "CR-10")
            text = text.replace(
                old, f"{old}\n{new}" if old[0] == "|" else f"{old}, `CR-10`"
            )
        (self.repository / REPORT).write_text(text, encoding="utf-8")
        self.commit("two IDs, one the start of the other")
        self.reviewed = self.git("rev-parse", "HEAD")
        refs = (f"{REPORT}#CR-1", f"{REPORT}#CR-10")
        for row in (f"| {refs[1]} | repair |", "| CR-10 | repair |"):
            with self.subTest(row=row):
                out = ("--out", str(self.directory / f"out-{len(row)}"))
                result = self.start(*out, refs=refs, answer=row)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(
                    result.stderr.partition(";")[0], f"TRIAGE_ROWS_MISSING: {refs[0]}"
                )

    def test_an_unreadable_finding_is_refused_with_its_reason_alone(self) -> None:
        for ref, reason in {
            f"{REPORT}#CR-09": f"{REPORT}#CR-09 is no finding of an active report",
            "docs/audits/none.md#CR-01": "docs/audits/none.md is not in this commit",
        }.items():
            with self.subTest(ref=ref):
                result = self.start(refs=(ref,))
                self.assertEqual(result.returncode, 2)
                self.assertEqual(
                    result.stderr.partition("; Next:")[0],
                    f"TRIAGE_FINDINGS_UNREADABLE: {reason}",
                )
        self.assertFalse((self.directory / "arguments").exists())

    def test_a_run_without_an_answer_is_a_failure(self) -> None:
        for name, answer, is_error in (("error", "text", True), ("empty", " ", False)):
            with self.subTest(run=name):
                result = self.start(
                    "--out",
                    str(self.directory / name),
                    answer=answer,
                    is_error=is_error,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stderr.count("TRIAGE_NO_ANSWER"), 1)
        self.command("claude", "#!/bin/bash\nexit 3\n")
        result = self.start("--out", str(self.directory / "failed"))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.count("TRIAGE_RUN_FAILED: claude ended with status 3"), 1
        )


if __name__ == "__main__":
    unittest.main()
