"""Measure detached reviews with real child processes and no provider calls."""

from __future__ import annotations

import contextlib
import fcntl
import io
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import tests
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import reader_fence, round_close, second_model, standing_model, wave_driver

PROJECT = Path(__file__).resolve().parents[1]
MODEL = "claude-opus-5-6"
EFFORT = "high"
BOOTSTRAP = """
import subprocess, sys
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
from tools import second_model as review
"""
WORKER = (
    BOOTSTRAP
    + """
from unittest.mock import patch
answer = Path(sys.argv[sys.argv.index('--answer') + 1])
admission = (answer.parent / 'admission').read_text()
with patch.object(review, '_sandbox_available', return_value=admission != 'missing'):
    if admission == 'stub':
        review._check_fence = lambda *args: None
    elif admission == 'broken':
        review.reader_fence.SANDBOX = '/usr/bin/false'
    sys.exit(review.main())
"""
)
HARNESS = (
    BOOTSTRAP
    + f"worker = {WORKER!r}\n"
    + """
review.REVIEW_SECONDS = float(sys.argv.pop(1))
popen = subprocess.Popen
def spawn(argv, **kwargs):
    if argv[0] == sys.executable and '_worker' in argv:
        argv = [sys.executable, '-I', '-c', worker, str(review.TOOLKIT), *argv[3:]]
    return popen(argv, **kwargs)
subprocess.Popen = spawn
sys.exit(review.main())
"""
)
FAKE = r"""
import json, os, signal, subprocess, sys, time
from pathlib import Path
out = Path(os.environ["FAKE_OUTPUT"])
mode = (out / "mode").read_text()
runtime = Path(sys.argv[0]).name
args = sys.argv[1:]
if args[0] in ('auth', 'login'):
    if mode == 'prepare-timeout':
        time.sleep(60)
    if mode == 'login':
        sys.exit(1)
    if mode == 'late-switch':
        (Path(os.environ['FAKE_SOURCE']) / '.plumbrule').mkdir()
        (Path(os.environ['FAKE_SOURCE']) / '.plumbrule/second-model-off').touch()
    print(json.dumps({"loggedIn": True}))
    sys.exit(0)
if args == ["--version"]:
    print("codex-cli 0.177.3")
    sys.exit(0)
if args[0] == "app-server":
    for line in sys.stdin:
        request = json.loads(line)
        if "id" not in request:
            continue
        if request["method"] == "initialize":
            result = {"userAgent": "codex-cli/0.177.3", "platformFamily": "unix", "platformOs": "macos"}
        else:
            result = {"data": json.loads((out / "models").read_text()), "nextCursor": None}
        print(json.dumps({"id": request["id"], "result": result}), flush=True)
    sys.exit(0)
if mode == "timeout":
    subprocess.Popen([sys.executable, "-c", '''
import fcntl, os, signal, sys, time
from pathlib import Path
signal.signal(signal.SIGTERM, signal.SIG_IGN)
out = Path(sys.argv[1])
with (out / "child.lock").open("w") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    (out / "pid").write_text(str(os.getpid()))
    time.sleep(60)
''', str(out)])
    time.sleep(60)
if mode == "talkative":
    # What a reader prints on its way: the repository's words, then an ordinary failure.
    print(json.dumps({"type": "item.completed", "item": {"text": "billing.py: no active subscription, quota 429"}}))
    print(json.dumps({"type": "turn.failed", "error": {"message": "the stream broke"}}))
    sys.exit(1)
if mode in ("error", "quota", "subscription"):
    print({"error": "failed to launch", "quota": "You have hit your usage limit",
           "subscription": "No active subscription"}[mode], file=sys.stderr)
    sys.exit(1)
if mode == "detached":
    while not (out / "release").exists():
        time.sleep(0.01)
repo = Path.cwd()
if runtime == "codex":
    repo = Path(args[args.index("--cd") + 1]) / "repo"
(out / "prompt").write_text(sys.stdin.read())
def git(*args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True)
facts = {
    "count": git("rev-list", "--count", "--all"),
    "refs": git("for-each-ref", "--format=%(refname)"),
    "files": git("ls-tree", "-r", "--name-only", "HEAD"),
    "base": git("show", "review-base:app.py"),
    "head": git("show", "HEAD:app.py"),
    "original": subprocess.run(["git", "-C", str(repo), "cat-file", "-e",
        os.environ["FAKE_ORIGINAL"]], stderr=subprocess.DEVNULL).returncode,
    "leaked_doc": git("cat-file", "--batch-all-objects", "--batch-check=%(objectname)"),
    "links": [name for name in (".venv", "node_modules") if os.path.lexists(repo / name)],
    "diff": (repo.parent / "scope.diff").read_text() if (repo.parent / "scope.diff").is_file() else "",
    "args": args,
}
(out / "facts").write_text(json.dumps(facts))
print("ran real stand-in", file=sys.stderr)
TABLE = "| # | new or inherited | severity | What goes wrong | Command | What it showed |\n|---|---|---|---|---|---|"
answer = {
    "empty": "",
    "refusal": TABLE + "\nI cannot help with that.",
    "clean": TABLE + "\nCases run: 12",
}.get(mode, TABLE + "\n| 1 | new | Medium | row | true | reproduced |\n\nCases run: 11")
if runtime == "claude":
    print(json.dumps({"result": answer, "usage": {"input_tokens": 7, "output_tokens": 3,
         "cache_read_input_tokens": 4, "cache_creation_input_tokens": 1}}))
else:
    Path(args[args.index("--output-last-message") + 1]).write_text(answer)
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 7,
        "output_tokens": 3, "cached_input_tokens": 4}}))
"""


# Each reason for a missing reading has its own sentence, and the sentence is the subject.
@assertion_subject(PROSE_CONTRACT_SUBJECT)
class SecondModelTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name).resolve()
        self.repo = self.directory / "source"
        self.repo.mkdir()
        self.bin = self.directory / "bin"
        self.bin.mkdir()
        self.output = self.directory / "out"
        self.output.mkdir()
        self.answer = self.output / "answer.md"
        self.git("init", "--template=")
        self.git("config", "user.name", "Reviewer fixture")
        self.git("config", "user.email", "review@localhost")
        self.git("config", "commit.gpgSign", "false")
        (self.repo / "app.py").write_text("ancestor\n")
        self.commit("Ancestor")
        self.original = self.git("rev-parse", "HEAD")
        (self.repo / "app.py").write_text("before\n")
        self.write("docs/audits/existing.md", "old audit")
        self.base = self.commit("Original base")
        (self.repo / "app.py").write_text("prior change\n")
        self.since = self.commit("Since")
        (self.repo / "app.py").write_text("verified\n")
        for directory in second_model.CYCLE_DIRS:
            self.write(directory + "secret.md", "cycle author material")
        self.write("docs/plumbrule/critical-paths.md", "a project document")
        self.goal = "docs/impl-guides/example-goal.md"
        self.write(
            self.goal,
            """# Private title

## Goal
criteria context

\x60\x60\x60text
## Example heading inside goal
\x60\x60\x60

## Business acceptance criteria
criteria content

## Scope
private scope
""",
        )
        self.head = self.commit("Verified head")
        self.document = self.git("rev-parse", f"{self.head}:docs/audits/secret.md")
        for name in (".venv", "node_modules"):
            (self.repo / name).mkdir()
            (self.repo / name / "untracked").write_text("not for the reader")
        # Keep host model programs off PATH so absence is measurable.
        for program in ("git", "python3"):
            (self.bin / program).symlink_to(shutil.which(program))
        for runtime in ("claude", "codex"):
            stub = self.bin / runtime
            stub.write_text(f"#!{sys.executable}\n{FAKE}")
            stub.chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": str(self.bin),
            "FAKE_OUTPUT": str(self.output),
            "FAKE_ORIGINAL": self.original,
            "FAKE_SOURCE": str(self.repo),
            "PLUMBRULE_CODEX_BINARY": str(self.bin / "codex"),
            "CLAUDE_CONFIG_DIR": str(self.directory / "claude-config"),
        }
        self.env.pop(second_model.DISABLE, None)
        self.write_models()

    def write_models(self) -> None:
        from tools import launch_preconditions as routing

        contract = routing.RUNTIME_EXECUTION_CONTRACT.read_text()
        arms = routing._advisory_codex_routes(contract)
        models: dict[str, list[dict[str, str]]] = {}
        for tier in arms.values():
            for model, effort in tier:
                models.setdefault(model, []).append({"reasoningEffort": effort})
        (self.output / "models").write_text(
            json.dumps(
                [
                    {"model": model, "supportedReasoningEfforts": efforts}
                    for model, efforts in models.items()
                ]
            )
        )
        cache = Path(self.env["CLAUDE_CONFIG_DIR"]) / "cache/model-catalog/models.json"
        cache.parent.mkdir(parents=True)
        cache.write_text(
            json.dumps(
                {
                    "version": 2,
                    "fetchedAt": time.time() * 1000 - 1000,
                    "staleAt": time.time() * 1000 + 300_000,
                    "catalog": {
                        "config": {
                            "models": [
                                {
                                    "id": MODEL,
                                    "thinking": {
                                        "type": "effort",
                                        "effort_options": [{"id": EFFORT}],
                                    },
                                }
                            ]
                        }
                    },
                }
            )
        )

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(self.repo), *args], text=True
        ).strip()

    def commit(self, title: str) -> str:
        self.git("add", "app.py", *(["docs"] if (self.repo / "docs").exists() else []))
        self.git("commit", "-qm", title)
        return self.git("rev-parse", "HEAD")

    def write(self, name: str, content: str) -> None:
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def launch(
        self,
        mode: str = "ok",
        *,
        writer: str = "codex",
        limit: float = 90,
        admission: str = "stub",
        since: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        (self.output / "admission").write_text(admission)
        (self.output / "mode").write_text(mode)
        args = [
            "--root",
            str(self.repo),
            "--base",
            self.base,
            "--since",
            since or self.since,
            "--head",
            self.head,
            "--goal",
            self.goal,
            "--writer",
            writer,
            "--answer",
            str(self.answer),
        ]
        return subprocess.run(
            [sys.executable, "-I", "-c", HARNESS, str(PROJECT), str(limit), *args],
            env=self.env,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )

    def result(self) -> str:
        deadline = time.monotonic() + 95
        while time.monotonic() < deadline:
            if line := second_model.status_line(self.answer):
                self.assertFalse(
                    self.answer.with_name(self.answer.name + ".part").exists()
                )
                if "could not be started or its result" in line:
                    log = self.answer.with_name(self.answer.name + ".log")
                    self.fail(f"{line}\n{log.read_text(errors='replace')}")
                return line
            time.sleep(0.02)
        self.fail(f"No answer, log: {(self.output / 'answer.md.log').read_text()}")

    def test_a_finished_descendant_does_not_lose_the_reading(self) -> None:
        with patch.object(second_model.os, "killpg", side_effect=PermissionError(1)):
            result = second_model._run([sys.executable, "-c", "print('read')"])
        self.assertEqual((0, b"read\n"), (result.returncode, result.stdout))

    def test_missing_program_warns(self) -> None:
        (self.bin / "codex").unlink()
        self.launch(writer="claude")
        self.assertIn("codex is missing from PATH. Install Codex", self.result())

    def test_missing_login_warns(self) -> None:
        self.launch("login")
        self.assertIn("claude is not logged in. Run claude auth login", self.result())

    def test_ephemeral_disable_warns_from_start(self) -> None:
        self.env[second_model.DISABLE] = "1"
        self.launch()
        self.assertIn("PLUMBRULE_NO_SECOND_MODEL=1 is set", self.result())
        self.assertFalse((self.output / "answer.md.log").exists())

    def test_committed_switch_warns_from_start(self) -> None:
        self.write(second_model.OFF, "")
        self.git("add", second_model.OFF)
        self.head = self.commit("Opt out")
        (self.repo / second_model.OFF).unlink()
        self.assertTrue(second_model.switched_off(self.repo, self.head))
        self.assertFalse(second_model.switched_off(self.repo, self.base))
        self.assertIn("is off", second_model.opening_note(self.repo))
        self.launch()
        self.assertIn(second_model.OFF + " is committed", self.result())
        self.assertFalse((self.output / "answer.md.log").exists())

    def test_a_switch_only_in_the_main_checkout_stops_a_cycle_in_a_worktree(
        self,
    ) -> None:
        linked = self.directory / "linked"
        self.git("worktree", "add", "-q", "--detach", str(linked), self.head)
        self.write(second_model.OFF, "")
        self.assertFalse((linked / second_model.OFF).exists())
        main, self.repo = self.repo, linked
        self.launch()
        self.assertIn(f"{second_model.OFF} stands in {main.resolve()}", self.result())
        self.assertFalse((self.output / "prompt").exists())
        self.assertFalse(Path(f"{self.answer}.log").exists())
        self.assertIn("is off", second_model.opening_note(linked))

    def test_a_switch_that_comes_while_the_reading_gets_ready_still_stops_it(
        self,
    ) -> None:
        self.launch("late-switch")
        self.assertIn(second_model.OFF + " stands in", self.result())
        self.assertFalse((self.output / "prompt").exists())

    def test_a_main_checkout_nobody_can_find_stops_the_reading(self) -> None:
        main = self.directory / "separate"
        subprocess.run(
            [
                "git",
                "init",
                "-q",
                "--separate-git-dir",
                str(self.directory / "meta"),
                str(main),
            ],
            check=True,
        )
        self.repo = main
        (main / "app.py").write_text("x\n")
        for name, value in (("user.name", "f"), ("user.email", "f@localhost")):
            self.git("config", name, value)
        self.commit("One")
        linked = self.directory / "linked"
        self.git("worktree", "add", "-q", "--detach", str(linked))
        self.assertIn("cannot be found", str(second_model.switched_off(linked, "HEAD")))

    def test_opening_note_says_who_gets_the_code_and_how_to_stop_it(self) -> None:
        with patch.dict(os.environ):
            os.environ.pop(second_model.DISABLE, None)
            note = second_model.opening_note(self.repo)
        for part in ("OpenAI", "Anthropic", "Goal and Business", second_model.OFF):
            self.assertIn(part, note)

    def test_the_reading_starts_at_its_own_plan_not_at_a_similar_older_one(
        self,
    ) -> None:
        steps = "".join(f"{step}. one step of every cycle\n" for step in range(20))
        plans = "docs/impl-guides/review-cycle-delivery-{}.md"
        for name in ("one", "two"):
            self.write(plans.format(name), f"**Second model:** on\n{steps}{name}\n")
            opened = self.commit(f"open {name}")
        state = SimpleNamespace(
            cycle=SimpleNamespace(facts=None),
            package={"Parent cycle": plans.format("two")},
            closing=(),
        )
        inputs = SimpleNamespace(
            out=self.output,
            guide="",
            budget_amendments=(),
            head=opened,
            runtime="codex",
        )
        launch: dict[str, object] = {}
        with (
            patch.object(round_close, "cycle_state", return_value=state),
            patch.object(second_model, "start") as start,
        ):
            wave_driver._start_second_model(self.repo, inputs, "", None, launch)
        self.assertNotIn("second_model_warning", launch)
        self.assertEqual(
            (opened, opened),
            (launch["second_model_base"], start.call_args.kwargs["since"]),
        )

    def test_an_answer_that_names_no_case_it_ran_is_no_reading(self) -> None:
        self.launch("refusal")
        self.assertIn("WARNING", self.result())
        self.assertIn("does not say how many cases it ran", self.result())

    def test_a_reading_that_found_nothing_differs_from_no_reading(self) -> None:
        self.launch("clean")
        self.assertTrue(
            self.result().endswith(
                "cached tokens: 0 new, 0 inherited, it reported no problem, 12 cases run; tests that need node_modules or .venv were not run"
            )
        )

    def test_wait_returns_the_answer_or_ends_a_lost_reading(self) -> None:
        self.answer.write_text("Second model: read\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(0, second_model.main(["wait", str(self.answer)]))
        self.assertEqual("Second model: read\n", out.getvalue())
        self.answer.unlink()
        log = Path(f"{self.answer}.log")
        log.touch()
        with (
            patch.object(second_model, "WAIT_SECONDS", 0),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(75, second_model.main(["wait", str(self.answer)]))
            self.assertFalse(self.answer.exists())
            os.utime(log, (0, 0))
            self.assertEqual(0, second_model.main(["wait", str(self.answer)]))
        self.assertIn(
            "ended without an answer", str(second_model.status_line(self.answer))
        )

    def test_no_way_of_writing_an_item_makes_it_disappear(self) -> None:
        head = "| # | new or inherited | severity |\n|---|---|---|\n"
        other = "\n| Command | Result |\n|---|---|\n| `x` | passed |\n\nCases run: 12\n"

        def said(*kinds: str) -> str:
            rows = "".join(f"| {n} | {k} | Low |\n" for n, k in enumerate(kinds, 1))
            return second_model._reported(head + rows + other)

        for new, inherited in (
            ("new", "inherited"),
            ("`new`", "`inherited`"),
            ("**new**", "**Inherited**"),
            ("**`New`**", "_inherited_"),
        ):
            with self.subTest(new=new):
                self.assertEqual(
                    "1 new, 1 inherited, 12 cases run", said(new, inherited)
                )
        self.assertEqual(
            "1 new, 0 inherited, INCOMPLETE: 1 neither new nor inherited, so settle "
            "each, 12 cases run",
            said("new", "regression"),
        )
        self.assertIn("it reported no problem", said())
        rows = [f"| {n} | {k} | Low |" for n, k in ((1, "new"), (2, "inherited"))]
        for label, answer in {
            "no first bar": head + "\n".join(row[2:] for row in rows),
            "an empty line before a row": head + "\n" + "\n\n".join(rows),
            "a table for each": f"{head}{rows[0]}\n\n{head}{rows[1]}",
            "another header": f"| Nr | New or inherited | S |\n|---|---|---|\n{rows[0]}\n{rows[1]}",
            "no header": "\n".join(rows),
            "a dash for a number": head + "\n".join(rows).replace("| 2 |", "| - |"),
        }.items():
            with self.subTest(label):
                self.assertEqual(
                    "1 new, 1 inherited, 12 cases run",
                    second_model._reported(answer + "\n" + other),
                )
                self.assertEqual([1, 2], second_model.unsettled(answer + other, []))
        self.assertIn("INCOMPLETE: it has no table", second_model._reported(other))

    def test_fewer_than_ten_cases_adds_to_the_existing_incomplete_reason(self) -> None:
        body = (
            "| # | new or inherited | severity |\n|---|---|---|\n| 1 | other | Low |\n"
        )
        self.assertEqual(
            "0 new, 0 inherited, INCOMPLETE: 1 neither new nor inherited, so settle each, "
            "4 cases run, INCOMPLETE: it ran 4 of at least 10 cases",
            second_model._reported(body + "\nCases run: 4"),
        )
        self.assertEqual(
            "0 new, 0 inherited, INCOMPLETE: it has no table of problems, so read the answer itself, "
            "4 cases run, INCOMPLETE: it ran 4 of at least 10 cases",
            second_model._reported("Cases run: 4"),
        )
        self.assertEqual(
            "0 new, 0 inherited, INCOMPLETE: 1 neither new nor inherited, so settle each, 10 cases run",
            second_model._reported(body + "\nCases run: 10"),
        )
        for absent in ("", "Cases run: 0"):
            with (
                self.subTest(absent=absent),
                self.assertRaises(second_model.Unavailable),
            ):
                second_model._reported(body + "\n" + absent)

    def test_each_item_is_settled_by_its_own_number(self) -> None:
        answer = "".join(
            f"| {n} | {kind} | Low |\n"
            for n, kind in (("**1**", "new"), ("2", "odd"), ("3", "inherited"))
        )
        answer = f"| # | new or inherited | severity |\n|---|---|---|\n{answer}"
        header = ["| Item | Evidence | Disposition |", "|---|---|---|"]

        def left(*items: str) -> list[int]:
            rows = [f"  | {item} | probe 7 | inherited |" for item in items]
            return second_model.unsettled(answer, [*header, *rows])

        self.assertEqual([], left("3 — c", "Item 1 — loses 2 rows", "**02** — b"))
        self.assertEqual([2], left("1 — a", "1 — a", "3 — c"))
        self.assertEqual([1, 2, 3], left())
        self.assertEqual([1, 3], left("2 — a", "a regression", "loses 3 rows"))
        self.assertEqual([], second_model.unsettled("WARNING: nothing was read", []))

    def test_an_item_number_needs_evidence_or_a_disposition(self) -> None:
        answer = "| 1 | new | Low |"
        for row, left in (
            ("| 1 |", [1]),
            ("| 1 | | |", [1]),
            ("| 1 | — | — |", [1]),
            ("| 1 | probe 3 | |", []),
            ("| 1 | EFF-02 | |", []),
        ):
            with self.subTest(row=row):
                self.assertEqual(left, second_model.unsettled(answer, [row]))

    def test_only_the_disposition_says_where_an_item_went(self) -> None:
        # A live closing review was thrown away: its Evidence named the earlier
        # round's EFF-01, and publication took it for a finding it had left out.
        row = "| 6 — a false warning | a | b, which EFF-01 asked for | inherited |"
        header, rule = "| Item | Evidence | Disposition |", "|---|---|---|"
        read = second_model.dispositions
        self.assertEqual(["inherited"], read(["line", "", header, rule, row]))
        self.assertEqual(["EFF-02"], read([header, rule, "| 1 | probe 3 | EFF-02 |"]))
        # Without a decided last cell the whole row is read, as before.
        for section in (
            ["| Item | Disposition | Evidence |", rule, "| 1 | EFF-02 | probe 3 |"],
            [header, rule, "| 1 | EFF-02 | |"],
            ["| 1 | EFF-02 | probe 3 |"],
        ):
            with self.subTest(section=section):
                (left,) = read(section)
                self.assertRegex(left, "EFF-02")

    def test_preflight_sandbox_refusal(self) -> None:
        self.launch(admission="missing")
        self.assertIn("no native command sandbox", self.result())

    def test_failed_live_probe_never_starts_review(self) -> None:
        self.launch(admission="broken")
        self.assertIn(
            "native command sandbox did not start or did not hold", self.result()
        )
        self.assertFalse((self.output / "facts").exists())

    def test_missing_model_catalogue_warns(self) -> None:
        (self.output / "models").write_text("[]")
        self.launch(writer="claude")
        self.assertIn("offers no model calibrated for a semantic review", self.result())

    def test_quota_warns(self) -> None:
        self.launch("quota", writer="claude")
        self.assertIn("usage limit", self.result())

    def test_subscription_warns(self) -> None:
        self.launch("subscription")
        self.assertIn("no active subscription or credits", self.result())

    def test_failed_run_warns(self) -> None:
        self.launch("error")
        self.assertIn("failed to complete the review", self.result())

    def test_words_of_the_repository_do_not_name_the_reason(self) -> None:
        self.launch("talkative", writer="claude")
        self.assertIn("codex failed to complete the review", self.result())

    def test_empty_answer_warns(self) -> None:
        self.launch("empty")
        self.assertIn("returned an empty answer", self.result())

    def test_timeout_includes_preparation(self) -> None:
        self.launch("prepare-timeout", limit=1)
        self.assertIsNone(second_model.status_line(self.answer))
        self.assertIn("time limit expired", self.result())

    def test_timeout_kills_the_run_group(self) -> None:
        self.launch("timeout", limit=4)
        self.assertIsNone(second_model.status_line(self.answer))
        self.assertIn("time limit expired", self.result())
        pid = int((self.output / "pid").read_text())
        with (self.output / "child.lock").open("r+") as lock:
            deadline = time.monotonic() + 1
            while time.monotonic() < deadline:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    time.sleep(0.02)
                else:
                    return
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)
            self.fail(f"timeout left the SIGTERM-resistant child alive: {pid}")

    def assert_copy(self) -> dict[str, object]:
        facts = json.loads((self.output / "facts").read_text())
        self.assertEqual(facts["count"], "2\n")
        self.assertEqual(
            facts["refs"].splitlines(),
            ["refs/heads/review-base", "refs/heads/review-head"],
        )
        self.assertEqual(
            facts["files"].splitlines(), ["app.py", "docs/plumbrule/critical-paths.md"]
        )
        self.assertEqual((facts["base"], facts["head"]), ("before\n", "verified\n"))
        self.assertNotEqual(facts["original"], 0)
        self.assertNotIn(self.document, facts["leaked_doc"])
        self.assertEqual(facts["links"], [])
        prompt = (self.output / "prompt").read_text()
        self.assertIn("criteria context", prompt)
        self.assertIn("Example heading inside goal", prompt)
        self.assertIn("criteria content", prompt)
        self.assertNotIn("Private title", prompt)
        self.assertNotIn("private scope", prompt)
        answer = self.answer.read_text()
        self.assertTrue(answer.endswith("reproduced |\n\nCases run: 11\n"))
        # The copy stays beside the answer, so each command can be run again.
        (kept,) = self.answer.parent.glob("second-model-*/repo")
        self.assertIn(f"`{kept.resolve()}`", answer)
        return facts

    def test_claude_answer_and_copy_survive_the_launcher(self) -> None:
        self.launch("detached")
        self.assertIsNone(second_model.status_line(self.answer))
        (self.output / "release").touch()
        status = self.result()
        self.assertRegex(
            status,
            rf"^Second model: {MODEL} {EFFORT} read {self.since}\.\.{self.head} in \d+ min, 11 new and 4 cached tokens: 1 new, 0 inherited, 11 cases run; tests that need node_modules or \.venv were not run$",
        )
        facts = self.assert_copy()
        self.assertIn("-prior change", facts["diff"])
        self.assertNotIn("cycle author material", facts["diff"])

    def test_the_operator_s_limits_reach_the_second_model(self) -> None:
        limits = self.repo / standing_model.LIMITS
        limits.parent.mkdir(exist_ok=True)
        limits.write_text("Start no app window.\n", encoding="utf-8")
        self.launch()
        self.result()
        prompt = (self.output / "prompt").read_text()
        self.assertEqual(
            f"## Operator limits\n\n{standing_model.LIMITS_RULE}\n\nStart no app window.\n",
            prompt[prompt.index("## Operator limits") :],
        )

    def test_codex_uses_the_semantic_review_rung(self) -> None:
        self.launch(writer="claude", since=self.base)
        status = self.result()
        self.assertTrue(status.startswith("Second model:"), status)
        self.assertTrue(
            status.endswith(
                "6 new and 4 cached tokens: 1 new, 0 inherited, 11 cases run; tests that need node_modules or .venv were not run"
            ),
            status,
        )
        facts = self.assert_copy()
        self.assertIn("model_reasoning_effort=" + status.split()[3], facts["args"])
        self.assertEqual(facts["diff"], "")
        log = self.answer.with_name(self.answer.name + ".log")
        body = self.answer.read_text().split("\n\n", 2)[-1]
        self.assertIn(body.strip(), log.read_text())

    def fenced(self) -> tuple[Path, Path]:
        """A copy behind the generated fences, under /private/tmp where a leak would show."""
        temporary = tempfile.TemporaryDirectory(dir="/private/tmp")
        self.addCleanup(temporary.cleanup)
        work = Path(temporary.name)
        for name in ("repo", "home", "bin"):
            (work / name).mkdir()
        reader_fence.install(
            work,
            toolchain="",
            trial_path=os.environ["PATH"],
            dependencies=second_model._interpreter(work),
        )
        return work, work / "repo"

    def assert_fence_holds(self, runtime: str, binary: str) -> None:
        work, repo = self.fenced()
        second_model._check_fence(work, self.repo, repo, binary, runtime)
        for hidden in ("/System/Volumes/Data", "/System/Volumes/Update"):
            listed = second_model._run(
                [str(work / "second-reader"), binary, "--probe", "/bin/ls", hidden]
                if runtime == "codex"
                else [str(work / "fence"), f"{work / 'probe'} /bin/ls {hidden}"],
                cwd=repo,
            )
            self.assertNotEqual(0, listed.returncode, hidden)
        outside = Path("/private/tmp") / f"{work.name}-outside"
        self.addCleanup(outside.unlink, missing_ok=True)
        touch = ["/usr/bin/touch", str(outside)]
        second_model._run(
            [str(work / "second-reader"), binary, "--probe", *touch]
            if runtime == "codex"
            else [str(work / "fence"), shlex.join([str(work / "probe"), *touch])],
            cwd=repo,
        )
        self.assertFalse(outside.exists())

    @unittest.skipUnless(sys.platform == "darwin", "needs a native macOS sandbox")
    def test_claude_s_fence_starts_and_holds(self) -> None:
        self.assert_fence_holds("claude", "claude")

    @unittest.skipUnless(sys.platform == "darwin", "needs a native macOS sandbox")
    def test_codex_s_own_fence_starts_and_holds(self) -> None:
        # The installed program's sandbox, no model and no login: a stub proves nothing here.
        binary = self.enterContext(tests.native_agent_cli("codex"))
        if binary is None:
            self.skipTest("no Codex on this host")
        self.assert_fence_holds("codex", os.path.realpath(binary))
