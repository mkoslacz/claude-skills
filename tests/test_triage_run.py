"""`tools/triage-run.sh`: the copy, the sandbox and the refusals, with a stand-in model."""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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


@gate_scope(WHOLE_TREE_SCOPE)
@unittest.skipUnless(sandbox_starts(), "needs a native sandbox that is not nested")
class TriageRunTests(unittest.TestCase):
    def setUp(self) -> None:
        # The run's directories stay, as the script's own copy does.
        self.directory = Path(tempfile.mkdtemp(prefix="triage-test-")).resolve()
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
        answer: object = "| Finding | Basket |",
        is_error: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                *prefix,
                *("/bin/bash", str(SCRIPT), "--root", str(self.repository)),
                *("--commit", self.reviewed, "--ref", f"{REPORT}#CR-01"),
                *("--model", "model-x", "--effort", "high"),
                *("--out", str(self.directory / "out"), *extra),
            ],
            env={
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
        rows = (work / "findings.md").read_text("utf-8").splitlines()
        self.assertEqual(rows.count(ROW), 1)
        prompt = (self.directory / "prompt").read_text("utf-8")
        given = (ROOT / "references/finding-triage.md").read_text("utf-8")
        inputs = set(re.findall(r"\{[a-z_]+\}", given)) - {"{id}"}
        self.assertEqual(len(inputs), 6)
        self.assertEqual({name for name in inputs if name in prompt}, set())
        arguments = (self.directory / "arguments").read_text("utf-8").splitlines()
        self.assertEqual(arguments[arguments.index("--model") + 1], "model-x")
        self.assertEqual(arguments[arguments.index("--effort") + 1], "high")
        # What the agent may reach: two tools, the probe as the only command, no own Git.
        self.assertEqual(arguments[arguments.index("--tools") + 1], "Bash,Read")
        self.assertEqual(
            [value for value in arguments if value.startswith("Bash(")],
            [f"Bash({work}/probe *)", "Bash(git *)"],
        )
        self.assertEqual(
            arguments[arguments.index("--disallowedTools") + 1], "Bash(git *)"
        )
        self.assertEqual(
            {"--safe-mode", "--restricted", "--strict-mcp-config"} - set(arguments),
            set(),
        )
        self.assertEqual(
            (self.directory / "out/triage.md").read_text("utf-8"),
            "| Finding | Basket |\n",
        )
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_a_trial_writes_only_in_its_folder_and_reads_no_home(self) -> None:
        work = self.copy(self.start())

        def trial(*command: str) -> int:
            # A plain file as output, as an agent's command log is.
            with (self.directory / "trial.log").open("w", encoding="utf-8") as log:
                return subprocess.run(
                    [str(work / "probe"), *command],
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
                [str(work / "probe"), "git", "-C", str(work / "repo"), *arguments],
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


if __name__ == "__main__":
    unittest.main()
