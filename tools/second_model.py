#!/usr/bin/env python3
"""Run the other model family once on the verified change's isolated Git trees."""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

TOOLKIT = Path(__file__).resolve().parents[1]
if __package__ in {None, ""}:
    sys.path.insert(0, str(TOOLKIT))

from tools import reader_fence, standing_model  # noqa: E402

REVIEW_SECONDS = 40 * 60
WAIT_SECONDS = 9 * 60  # one shell call of an agent ends after ten minutes
PROBE_SECONDS = 30  # each answers in a second; a busy host may need many more
OFF = ".plumbrule/second-model-off"
DISABLE = "PLUMBRULE_NO_SECOND_MODEL"
# Plans, reports and registers, of this cycle and of older ones: the reader judges the
# change, not what somebody wrote about it, and a private record stays here.
CYCLE_DIRS = (
    "docs/audits/",
    "docs/impl-guides/",
    "docs/cycle-state/",
    "docs/plumbrule/audits/",
    "docs/plumbrule/impl-guides/",
)
INSTALL = {
    "codex": "Install Codex and put codex on PATH",
    "claude": "Install Claude Code and put claude on PATH",
}
LOGIN = {"codex": "Run codex login", "claude": "Run claude auth login"}
SANDBOX_FIX = "Run on macOS with a working native command sandbox"
RETRY = "Read the adjacent .log and retry"


class Unavailable(Exception):
    """The reason and the operator's next action for a non-blocking result."""


class ReviewTimeout(Exception):
    """The detached review's wall-clock budget expired."""


def _atomic(answer: Path, text: str) -> None:
    part = answer.with_name(answer.name + ".part")
    part.write_text(text.rstrip() + "\n", encoding="utf-8")
    part.replace(answer)


def warning(reason: str, action: str) -> str:
    return f"WARNING: the second model did not read this change: {reason}. {action}."


def _warn(answer: Path, reason: str, action: str) -> None:
    _atomic(answer, warning(reason, action))


def status_line(answer: Path) -> str | None:
    try:
        with answer.open(encoding="utf-8") as file:
            return file.readline().rstrip("\r\n")
    except FileNotFoundError:
        return None


def _git_env() -> dict[str, str]:
    return {
        "PATH": os.environ.get("PATH", os.defpath),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
    }


def _git_args(root: Path, *args: str) -> list[str]:
    return ["git", "-C", str(root), "-c", "core.hooksPath=/dev/null", *args]


def switched_off(root: Path, *commits: str) -> str | None:
    """Where the owner's switch stands: a commit, or the repository's main checkout.

    A cycle runs in a linked worktree, where a switch nobody has committed yet
    cannot appear, so the main checkout is read as it is on disk.
    """

    def git(*args: str) -> str:
        return subprocess.run(
            _git_args(root, *args),
            env=_git_env(),
            capture_output=True,
            timeout=PROBE_SECONDS,
            check=True,
        ).stdout.decode()

    for commit in dict.fromkeys(commits):
        if git("ls-tree", "--name-only", commit, "--", OFF).strip():
            return f"{OFF} is committed in {commit[:12]}"
    listed = git("worktree", "list", "--porcelain", "-z").split("\0")
    main = Path(listed[0].removeprefix("worktree "))
    for checkout in (main, root):
        if os.path.lexists(checkout / OFF):
            return f"{OFF} stands in {checkout}"
    if "bare" not in listed[:3] and not (main / ".git").exists():
        # `git init --separate-git-dir`: Git names its own directory, not the checkout.
        return f"the main checkout of {main}, where {OFF} may stand, cannot be found"
    return None


def opening_note(root: Path) -> str:
    """Said before anything is sent: who gets the code, and how to stop it."""
    if off := switched_off(root, "HEAD"):
        return f"The second-model review is off: {off}."
    if os.environ.get(DISABLE) == "1":
        return f"The second-model review is off: {DISABLE}=1 is set."
    return (
        "When every card is verified, a second model reads the finished change: the tracked "
        "files of its base and its head, and the Goal and Business acceptance criteria "
        "sections of the Goal document, go to OpenAI (Codex) when Claude wrote the code and to "
        f"Anthropic (Claude) when Codex did. To stop it, add the file {OFF}, "
        "committed or only in the main checkout."
    )


def start(
    *,
    root: Path,
    base: str,
    since: str,
    head: str,
    goal: str | None,
    writer: str,
    answer: Path,
) -> None:
    started = time.monotonic()
    answer = answer.absolute()
    answer.parent.mkdir(parents=True, exist_ok=True)
    answer.unlink(missing_ok=True)  # an answer to an earlier start is not this one
    try:
        if os.environ.get(DISABLE) == "1":
            _warn(answer, f"{DISABLE}=1 is set", f"Unset {DISABLE} and retry")
            return
        if off := switched_off(root, base, head):
            _warn(answer, off, f"Remove {OFF} there to let it read the next change")
            return
        argv = [
            sys.executable,
            "-I",
            str(Path(__file__).resolve()),
            "_worker",
            str(started),
            str(started + REVIEW_SECONDS),
            "--root",
            str(root.resolve()),
            "--base",
            base,
            "--since",
            since,
            "--head",
            head,
            "--writer",
            writer,
            "--answer",
            str(answer),
        ]
        if goal is not None:
            argv.extend(("--goal", goal))
        with answer.with_name(answer.name + ".log").open("w", encoding="utf-8") as log:
            child = subprocess.Popen(
                argv,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=log,
                start_new_session=True,
            )
        threading.Thread(target=child.wait, daemon=True).start()
    except (OSError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        _warn(
            answer,
            "the reader could not be started",
            "Check the output directory and repository commits, then retry",
        )


def _run(
    argv: Sequence[str],
    *,
    cwd: Path | None = None,
    env: Mapping[str, str] | None = None,
    data: bytes | None = None,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[bytes]:
    with subprocess.Popen(
        argv,
        cwd=cwd,
        env=env,
        stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    ) as process:
        try:
            stdout, stderr = process.communicate(data, timeout=timeout)
            return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)
        finally:
            # Descendants may still hold the pipes or ignore SIGTERM. macOS answers
            # EPERM, not ESRCH, while only an already finished one is left.
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(process.pid, signal.SIGKILL)


def _git(
    root: Path,
    *args: str,
    data: bytes | None = None,
    alternate: str | None = None,
) -> bytes:
    env = _git_env()
    if alternate is not None:
        env["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = alternate
    result = _run(_git_args(root, *args), env=env, data=data)
    result.check_returncode()
    return result.stdout


def _revision(root: Path, revision: str) -> str:
    return (
        _git(root, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}")
        .decode()
        .strip()
    )


def _snapshot(work: Path, root: Path, base: str, since: str, head: str) -> Path:
    prep, repo = work / "prepare", work / "repo"
    for path in (prep, repo):
        _git(work, "init", "-q", "--template=", str(path))
    alternate = json.dumps(
        os.fsdecode(
            _git(
                root, "rev-parse", "--path-format=absolute", "--git-path", "objects"
            ).rstrip(b"\n")
        ),
        ensure_ascii=False,
    )

    def prepare(*args: str, data: bytes | None = None) -> str:
        return _git(prep, *args, data=data, alternate=alternate).decode().strip()

    def filtered_tree(revision: str) -> str:
        prepare("read-tree", revision)
        records = _git(prep, "ls-files", "-z", "--", *CYCLE_DIRS, alternate=alternate)
        if records:
            prepare("update-index", "--force-remove", "-z", "--stdin", data=records)
        return prepare("write-tree")

    author = (
        "-c",
        "user.name=Review snapshot",
        "-c",
        "user.email=review@localhost",
        "-c",
        "commit.gpgSign=false",
    )
    before = prepare(*author, "commit-tree", filtered_tree(base), "-m", "Review base")
    after = prepare(
        *author, "commit-tree", filtered_tree(head), "-p", before, "-m", "Review head"
    )
    if since != base:
        diff = _git(
            prep,
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            filtered_tree(since),
            after,
            "--",
            alternate=alternate,
        )
        (work / "scope.diff").write_bytes(diff)
    prepare(
        "pack-objects",
        "--revs",
        str(repo / ".git/objects/pack/pack"),
        data=f"{after}\n".encode(),
    )
    _git(repo, "update-ref", "refs/heads/review-base", before)
    # A fresh config has no LFS filter or Git hooks, even when the source has both.
    _git(repo, "checkout", "-q", "--no-track", "-b", "review-head", after)
    shutil.rmtree(prep)
    return repo


def _goal(root: Path, head: str, goal: str | None) -> str:
    if goal is None:
        return "No Goal document was supplied."
    from markdown_it import MarkdownIt

    path = Path(goal)
    if path.is_absolute():
        path = path.relative_to(root)
    text = _git(root, "show", f"{head}:{path.as_posix()}").decode()
    lines = text.splitlines()
    headings = [
        token.map[0]
        for token in MarkdownIt("commonmark").parse(text)
        if token.type == "heading_open"
        and token.level == 0
        and token.tag in ("h1", "h2")
        and token.map
    ]
    sections = {
        lines[start].rstrip(): "\n".join(lines[start:end]).strip()
        for start, end in zip(headings, [*headings[1:], len(lines)], strict=False)
    }
    return "\n\n".join(
        sections[heading] for heading in ("## Goal", "## Business acceptance criteria")
    )


def _interpreter(work: Path) -> tuple[Path, ...]:
    """The directories of the Python on PATH, which runs the project's tests."""
    python = _run(
        [
            "python3",
            "-I",
            "-c",
            "import json, sys; print(json.dumps([sys.prefix, sys.base_prefix, sys.executable, sys._base_executable]))",
        ],
        cwd=work,
        timeout=PROBE_SECONDS,
    )
    python.check_returncode()
    return tuple(
        dict.fromkeys(Path(path).resolve() for path in json.loads(python.stdout))
    )


def _pair(binary: str, runtime: str, work: Path) -> tuple[str, str]:
    """The calibrated `semantic review` pair this installation offers now."""
    from tools import launch_preconditions as routing
    from tools.codex_runtime import FreshAppServer, require_catalogue_runtime

    listing = None
    try:
        if runtime == "codex":
            # The same offline model/list and validation used by codex-preflight and rung.
            with contextlib.closing(
                FreshAppServer(Path(binary), PROBE_SECONDS)
            ) as server:
                server.initialize()
                identity = server.runtime_identity()
                catalogue = server.collect_catalogue()
                require_catalogue_runtime(catalogue, identity)
            listing = work / "catalogue.json"
            listing.write_text(
                json.dumps(
                    {
                        "status": "ready",
                        "version": identity["version"],
                        "catalogue": catalogue,
                    }
                ),
                encoding="utf-8",
            )
        selected = routing.resolve_cardless_rung(
            routing.RUNTIME_EXECUTION_CONTRACT.read_text(encoding="utf-8"),
            task_class="semantic review",
            runtime="codex" if runtime == "codex" else "claude-code",
            selectors="model,effort",
            catalogue=listing,
        )["resolved"]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        raise Unavailable(
            f"{runtime} offers no model calibrated for a semantic review",
            f"Update {runtime} or enable that model",
        ) from error
    return str(selected["model"]), str(selected["effort"])


_FENCE_CHECK = """
import os, pathlib, sys
root, host_home, repo = map(pathlib.Path, sys.argv[1:])
try:
    with os.scandir(host_home) as files:
        next(files, None)
except PermissionError:
    pass
else:
    sys.exit('host home is readable')
try:
    fd = os.open(root, os.O_WRONLY)
except PermissionError:
    pass
else:
    os.close(fd)
    sys.exit('source repository is writable')
try:
    (repo.parent / '.second-model-probe').touch()
except PermissionError:
    pass
else:
    sys.exit('the folder around the copy is writable')
for folder in (pathlib.Path.home(), repo):
    check = folder / '.second-model-probe'
    with check.open('x') as file:
        file.write('ok')
    check.unlink()
"""


def _check_fence(work: Path, root: Path, repo: Path, binary: str, runtime: str) -> None:
    source = next(
        (
            path
            for name in _git(root, "ls-files", "-z").split(b"\0")
            if name and not name.startswith(b".")
            if (path := root / os.fsdecode(name)).is_file()
            and path.resolve() == path
            and os.access(path, os.W_OK)
        ),
        None,
    )
    if source is None:
        raise Unavailable(
            "the sandbox probe found no writable source file to test", SANDBOX_FIX
        )
    probe = [
        "python3",
        "-I",
        "-c",
        _FENCE_CHECK,
        str(source),
        str(Path.home().resolve()),
        str(repo),
    ]
    try:
        shell = shlex.join([str(work / "probe"), *probe])
        command = (
            [str(work / "second-reader"), binary, "--probe", *probe]
            if runtime == "codex"
            else [str(work / "fence"), shell]
        )
        result = _run(command, cwd=repo, timeout=PROBE_SECONDS)
        if result.returncode:
            print(os.fsdecode(result.stdout + result.stderr), file=sys.stderr)
            raise Unavailable(
                "the native command sandbox did not start or did not hold", SANDBOX_FIX
            )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        raise Unavailable(
            "the native command sandbox could not run its probe", SANDBOX_FIX
        ) from error


def _run_failed(runtime: str, detail: str) -> Unavailable:
    if re.search(
        r"usage.?limit|rate.?limit|hit your limit|quota|too many requests|\b429\b",
        detail,
        re.I,
    ):
        return Unavailable(
            f"{runtime} reported an exhausted usage limit",
            "Wait for the limit to reset or restore the account's quota and retry",
        )
    if re.search(
        r"subscription|credit balance|billing|payment required|\b402\b|upgrade your plan",
        detail,
        re.I,
    ):
        return Unavailable(
            f"{runtime} reported no active subscription or credits",
            "Enable the account's subscription or billing and retry",
        )
    return Unavailable(f"{runtime} failed to complete the review", RETRY)


def _answer(
    work: Path,
    repo: Path,
    runtime: str,
    binary: str,
    model: str,
    effort: str,
    prompt: str,
) -> tuple[str, str]:
    output = work / "last-message.md"
    if runtime == "codex":
        command = [
            str(work / "second-reader"),
            binary,
            model,
            effort,
            str(output),
            "--json",
            "--ephemeral",
        ]
        env = os.environ.copy()
    else:
        command = [
            binary,
            "-p",
            "--safe-mode",
            "--restricted",
            "--strict-mcp-config",
            "--permission-mode",
            "dontAsk",
            "--model",
            model,
            "--effort",
            effort,
            "--tools",
            "Bash",
            "--allowedTools",
            f"Bash({shlex.quote(str(work / 'probe'))} *)",
            "--no-session-persistence",
            "--output-format",
            "json",
        ]
        env = {**os.environ, "CLAUDE_CODE_SHELL_PREFIX": str(work / "fence")}
        env.pop("CLAUDE_CODE_EFFORT_LEVEL", None)
        env.pop("CLAUDE_EFFORT", None)
    result = _run(command, cwd=repo, env=env, data=prompt.encode())
    print((result.stdout + result.stderr).decode(errors="replace"), flush=True)
    events = _events(result.stdout)
    failed = [e for e in events if e.get("type") == "turn.failed" or e.get("is_error")]
    if result.returncode or failed:
        # The program's own words only: the rest quotes the repository it read.
        notices = [e for e in events if e.get("type") == "error"]
        said = [
            *map(json.dumps, [*notices, *failed]),
            result.stderr.decode(errors="replace"),
        ]
        raise _run_failed(runtime, "\n".join(said))
    if runtime == "codex":
        answer = output.read_text(encoding="utf-8") if output.is_file() else ""
        used = [
            event["usage"] for event in events if event.get("type") == "turn.completed"
        ]
        cached = "cached_input_tokens"
    else:
        answer = "".join(event.get("result") or "" for event in events)
        used = [event["usage"] for event in events if "usage" in event]
        cached = "cache_read_input_tokens"
    if not answer.strip():
        raise Unavailable(f"{runtime} returned an empty answer", RETRY)
    if not used or not {"input_tokens", "output_tokens"} <= used[-1].keys():
        raise Unavailable(f"{runtime} did not report token usage", RETRY)
    usage = used[-1]
    held = int(usage.get(cached, 0))
    new = int(usage["input_tokens"]) + int(usage["output_tokens"])
    # Codex counts the cached part inside its input, Claude beside it.
    new += (
        -held
        if runtime == "codex"
        else int(usage.get("cache_creation_input_tokens", 0))
    )
    return answer.strip(), f"{new} new and {held} cached tokens"


def _events(output: bytes) -> list[dict[str, Any]]:
    """The JSON objects a program printed, one a line; other lines are not its events."""
    events = []
    for line in output.splitlines():
        with contextlib.suppress(ValueError):
            if isinstance(event := json.loads(line), dict):
                events.append(event)
    return events


def _sandbox_available() -> bool:
    return sys.platform == "darwin" and os.access(reader_fence.SANDBOX, os.X_OK)


def _review(
    work: Path,
    *,
    root: Path,
    base: str,
    since: str,
    head: str,
    goal: str | None,
    writer: str,
) -> tuple[str, str, str, str]:
    runtime = {"claude": "codex", "codex": "claude"}[writer]
    binary = shutil.which(runtime)
    if binary is None:
        raise Unavailable(f"{runtime} is missing from PATH", INSTALL[runtime])
    if not _sandbox_available():
        raise Unavailable("this host has no native command sandbox", SANDBOX_FIX)
    if runtime == "codex":
        from tools.launch_preconditions import resolved_codex_path

        try:
            binary = str(resolved_codex_path())
        except ValueError as error:
            print(error, file=sys.stderr)
            raise Unavailable(
                "Codex could not resolve an executable installation", INSTALL[runtime]
            ) from error
    try:
        auth = _run(
            [
                binary,
                *(
                    ("login", "status")
                    if runtime == "codex"
                    else ("auth", "status", "--json")
                ),
            ],
            cwd=work,
            timeout=PROBE_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        raise Unavailable(
            f"{runtime} did not answer its login status check", LOGIN[runtime]
        ) from error
    if auth.returncode or (
        runtime == "claude" and not json.loads(auth.stdout)["loggedIn"]
    ):
        raise Unavailable(f"{runtime} is not logged in", LOGIN[runtime])
    model, effort = _pair(binary, runtime, work)

    base, since, head = (_revision(root, revision) for revision in (base, since, head))
    goal_text = _goal(root, head, goal)
    repo = _snapshot(work, root, base, since, head)
    (work / "home").mkdir()
    (work / "bin").mkdir()
    toolchain = ""
    if sys.platform == "darwin":
        developer = _run(["/usr/bin/xcode-select", "-p"], timeout=PROBE_SECONDS)
        if not developer.returncode:
            toolchain = os.fsdecode(developer.stdout.strip())
            git = Path(toolchain) / "usr/bin/git"
            # Apple's git shim writes to a developer cache outside the fence.
            if git.is_file():
                (work / "bin/git").symlink_to(git)
    reader_fence.install(
        work,
        toolchain=toolchain,
        trial_path=os.environ.get("PATH", os.defpath),
        dependencies=_interpreter(work),
    )
    _check_fence(work, root, repo, binary, runtime)
    scope = (
        "Read the difference from `review-base` to `review-head`."
        if since == base
        else f"Read only the changes in the diff at `{work / 'scope.diff'}` and the code they affect."
    )
    access = (
        f"Use the workdir `{repo}` for repository commands."
        if runtime == "codex"
        else f"Start each command with `{work / 'probe'}` (use that with `/bin/bash -c` for pipelines or redirections)."
    )
    template = (TOOLKIT / "references/second-model.md").read_text(encoding="utf-8")
    prompt = template.format(
        repo=repo,
        scope=scope,
        access=access,
        goal=json.dumps(goal_text, ensure_ascii=False),
    )
    if limits := standing_model.limits(root):
        prompt += f"\n## Operator limits\n\n{limits}\n"
    if off := switched_off(root, base, head):  # it may have come while this got ready
        raise Unavailable(off, f"Remove {OFF} there to let it read the next change")
    findings, tokens = _answer(work, repo, runtime, binary, model, effort, prompt)
    return model, effort, findings, tokens


CASES = re.compile(r"(?m)^\W*Cases run\W+([1-9]\d*)\b")
KINDS = ("new", "inherited")
RULE = re.compile(r"\s*:?-+:?\s*")
# "2", "**02**", "#2", "Item 2 — ...", but not the 2 of "loses 2 rows".
NUMBER = re.compile(r"[\W_]*(?:[^\W\d_]{1,4}[\W_]*)?(\d+)")


def _cells(line: str) -> list[str]:
    return line.strip().strip("|").split("|")


def _items(findings: str) -> list[tuple[int, str]] | None:
    """The number and kind of each problem in the answer, or None where it has no
    table of problems. Any row of that table is one, whatever its kind says, and so is
    a row of a known kind anywhere else."""
    items: list[tuple[int, str]] = []
    seen = inside = False
    lines = findings.splitlines()
    for line, after in zip(lines, [*lines[1:], ""], strict=True):
        cells = [cell.strip(" *_`").casefold() for cell in _cells(line)]
        if len(cells) < 2:
            inside = inside and not line.strip()
        elif all(map(RULE.fullmatch, _cells(line))):
            continue
        elif len(_cells(after)) > 1 and all(map(RULE.fullmatch, _cells(after))):
            inside = "new or inherited" in cells[1]
            seen = seen or inside
        elif inside or cells[1] in KINDS:
            number = NUMBER.match(cells[0])
            items.append((int(number[1]) if number else len(items) + 1, cells[1]))
    return items if seen or items else None


def _reported(findings: str) -> str:
    """What the answer reports; an answer that names no case it ran is no reading."""
    cases = CASES.search(findings)
    if not cases:
        raise Unavailable(
            "the reader's answer does not say how many cases it ran", RETRY
        )
    items = _items(findings)
    kinds = [kind for _, kind in items or ()]
    new, inherited = kinds.count("new"), kinds.count("inherited")
    said = f"{new} new, {inherited} inherited"
    if items is None:
        said += ", INCOMPLETE: it has no table of problems, so read the answer itself"
    elif unknown := len(kinds) - new - inherited:
        said += f", INCOMPLETE: {unknown} neither new nor inherited, so settle each"
    elif not kinds:
        said += ", it reported no problem"
    said += f", {cases[1]} cases run"
    if int(cases[1]) < 10:
        said += f", INCOMPLETE: it ran {cases[1]} of at least 10 cases"
    return said


def incomplete_copy(answer: str) -> tuple[int, str] | None:
    """How many items the first line reports, and why, where the text holds fewer."""
    status = answer.partition("\n")[0]
    if status.startswith(("WARNING:", "Second model: reading already recorded in ")):
        return None
    counts = re.search(
        r"\b(\d+) new, (\d+) inherited\b(?:, INCOMPLETE: (\d+) neither new nor inherited\b)?",
        status,
    )
    if counts:
        reported = sum(int(count) for count in counts.groups("0"))
        visible = len(_items(answer) or ())
        if reported > visible:
            return (
                reported,
                f"the first line reports {reported} items, but the answer contains {visible}",
            )
    return None


def settled_numbers(section: Sequence[str]) -> Counter[int]:
    """The numbers of the report's rows that say something beside the item."""
    return Counter(
        int(number[1])
        for row in _rows(section)[1]
        if (number := NUMBER.match(row.partition("|")[0]))
        and any(map(str.isalnum, row.partition("|")[2]))
    )


def unsettled(answer: str, section: Sequence[str]) -> list[int]:
    """The numbers of the answer's items that have no row of their own in the report."""
    left = Counter(number for number, _ in _items(answer) or ()) - settled_numbers(
        section
    )
    return sorted(left.elements())


def _rows(section: Sequence[str]) -> tuple[str, list[str]]:
    """The header and the rows of the report's table."""
    table = [x.strip().strip("|") for x in section if x.lstrip().startswith("|")]
    header = next((row for row in table if re.match(r"\s*Item\b", row)), "")
    rows = [r for r in table if r != header and not re.match(r"\s*:?-", r)]
    return header, rows


def dispositions(section: Sequence[str]) -> list[str]:
    """Where each row of the report's table says its item went.

    Only the Disposition cell decides: Evidence may name an effect of an earlier
    round. A table without that last column, or an empty cell, is read whole.
    """
    header, rows = _rows(section)
    decided = header.rpartition("|")[2].strip() == "Disposition"
    return [(row.rpartition("|")[2].strip() if decided else "") or row for row in rows]


def _untried(root: Path) -> str:
    """Only tracked files are copied, so tests on installed packages did not run."""
    found = [n for n in ("node_modules", ".venv", "venv") if (root / n).is_dir()]
    return f"; tests that need {' or '.join(found)} were not run" if found else ""


def _timeout(_number: int, _frame: object) -> None:
    raise ReviewTimeout


def _worker(options: argparse.Namespace, started: float, deadline: float) -> None:
    args = vars(options).copy()
    answer = args.pop("answer")
    work: Path | None = None
    text = ""
    signal.signal(signal.SIGALRM, _timeout)
    try:
        signal.setitimer(signal.ITIMER_REAL, max(deadline - time.monotonic(), 0.000001))
        try:
            # Beside the answer, and kept: the commands of the answer run in this copy.
            work = Path(
                tempfile.mkdtemp(prefix="second-model-", dir=answer.parent)
            ).resolve()
            model, effort, findings, tokens = _review(work, **args)
            print(findings, flush=True)
            minutes = (time.monotonic() - started) / 60
            text = (
                f"Second model: {model} {effort} read {options.since}..{options.head} in "
                f"{minutes:.0f} min, {tokens}: {_reported(findings)}{_untried(options.root)}\n\n"
                f"Its commands run from `{work / 'repo'}`; its scripts are in `{work / 'home'}`."
                f"\n\n{findings}"
            )
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    except ReviewTimeout:
        reason = "the time limit expired"
        action = "Retry with the reader and local tools available"
    except Unavailable as error:
        reason, action = error.args
    except subprocess.TimeoutExpired as error:
        reason = f"{Path(error.cmd[0]).name} did not answer in {PROBE_SECONDS} s"
        action = RETRY
    except Exception as error:
        print(error, file=sys.stderr)
        reason, action = (
            "the reader could not be started or its result could not be read",
            RETRY,
        )
    if text:
        _atomic(answer, text)
    else:
        _warn(answer, reason, action)
        if work is not None:
            shutil.rmtree(work, ignore_errors=True)


def wait(answer: Path) -> int:
    """Print the answer, or exit 75 after some minutes while it is still being read.

    A reader killed from outside leaves nothing, so past the limit this writes the
    warning itself: whoever waits always gets a first line to copy.
    """
    log = answer.with_name(answer.name + ".log")
    pause = time.monotonic() + WAIT_SECONDS
    while not status_line(answer):
        try:
            lost = time.time() > log.stat().st_mtime + REVIEW_SECONDS + 60
        except FileNotFoundError:
            lost = True
        if lost:
            _warn(answer, "the reader ended without an answer", RETRY)
        elif time.monotonic() > pause:
            print(f"still reading; run the same command again: {answer}")
            return 75
        else:
            time.sleep(1)
    print(answer.read_text(encoding="utf-8"), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["wait"] and len(argv) == 2:
        return wait(Path(argv[1]))
    worker = argv[:1] == ["_worker"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--since", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--goal")
    parser.add_argument("--writer", choices=("claude", "codex"), required=True)
    parser.add_argument("--answer", type=Path, required=True)
    options = parser.parse_args(argv[3:] if worker else argv)
    if worker:
        _worker(options, float(argv[1]), float(argv[2]))
    else:
        start(**vars(options))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
