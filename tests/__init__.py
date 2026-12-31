"""Offline regression tests for the repository-local V4 lineage graph.

Importing this package is the suite's single entry point — ``unittest discover -s tests
-t .`` and ``python3 -m unittest tests.test_x`` both go through it — so it is the one
place where ``git`` resolution can be fixed for every ``git`` argv0 in the suite at once,
in this process and in every child that inherits its environment.

Apple's ``/usr/bin/git`` is an ``xcselect`` shim and on a stock macOS host it is the only
``git`` on ``PATH``; each spawn pays the shim's resolution before Git itself starts.
Prepending a directory holding **exactly** one entry — a ``git`` link to the active
developer binary — removes that cost.  Prepending the developer ``bin`` itself would not:
that directory also carries Xcode's ``python3``, and shadowing the operator's interpreter
with it turned every documented probe into a non-measurement, which is the failure
``references/scratch_workspace.py`` records beside the same technique.

This is a speed change and fails soft in every direction.  A host with no
``xcode-select``, no active developer toolchain, no resolvable Git, or no writable
temporary directory keeps the ambient ``git`` and the suite starts normally — it must
never become a new way for the suite to refuse to start.

The same entry point keeps every test off the host's agent CLIs, and that part does not
fail soft. ``claude`` and ``codex`` resolve to stand-ins that refuse, ``CLAUDE_CONFIG_DIR``
names an empty directory so no host model catalogue is read, and this process refuses to
start a host ``claude``/``codex`` by path. Measured before it existed: a stub-toolkit
``close-round --final`` slept out the host cache's launch margin and then ran a real
``claude -p`` (`docs/audits/pragmatic-review-report-v137.md#CR-01`). A declared native
probe admits one host CLI with ``native_agent_cli``.
"""

import atexit
import contextlib
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator

from tests.artifact_layout import install_selected_layout

os.environ["PLUMBRULE_NO_SECOND_MODEL"] = "1"
# A test never takes the standing model this host's operator chose.
os.environ["PLUMBRULE_NO_STANDING_MODEL"] = "1"

_git_config_count = int(os.environ.get("GIT_CONFIG_COUNT", "0"))
os.environ[f"GIT_CONFIG_KEY_{_git_config_count}"] = ".".join(("maintenance", "auto"))
os.environ[f"GIT_CONFIG_VALUE_{_git_config_count}"] = "false"
os.environ["GIT_CONFIG_COUNT"] = str(_git_config_count + 1)

# The shim directory names itself so a child can recognise the one it inherited on `PATH`
# instead of resolving the toolchain and building a second directory of its own.
GIT_SHIM_PREFIX = "plumbrule-suite-git-"


def resolve_developer_git() -> str | None:
    """Return the active developer ``git``, or ``None`` when the host has none.

    The resolution belongs to `references/scratch_workspace.py`, which already lstats
    ``/usr/bin/xcode-select``, runs it with no ambient developer override, bounds the
    subprocess, and accepts only a regular executable file.  This is the fail-soft
    wrapper around that helper and deliberately not a second implementation of it.
    """

    try:
        from references.scratch_workspace import _child_git_executable

        return _child_git_executable()
    except Exception:
        return None


def inherited_git_shim() -> str | None:
    """Return the live shim directory this process inherited, or ``None``.

    Only the leading ``PATH`` entry counts, and only when it still holds a ``git`` link
    that resolves to something executable: a directory left behind by a parent that has
    already exited is not reused.
    """

    first = os.environ.get("PATH", "").split(os.pathsep)[0]
    if not first or not os.path.basename(first).startswith(GIT_SHIM_PREFIX):
        return None
    link = os.path.join(first, "git")
    if not os.path.islink(link) or not os.access(link, os.X_OK):
        return None
    return first


def install_developer_git_on_path() -> str | None:
    """Put the developer ``git`` ahead of the xcrun shim for this process and its children.

    Returns the prepended directory, or ``None`` when nothing was changed.
    """

    if sys.platform != "darwin":
        return None
    inherited = inherited_git_shim()
    if inherited is not None:
        return inherited
    git = resolve_developer_git()
    if git is None:
        return None
    try:
        directory = tempfile.mkdtemp(prefix=GIT_SHIM_PREFIX)
    except OSError:
        return None
    try:
        os.symlink(git, os.path.join(directory, "git"))
    except OSError:
        shutil.rmtree(directory, ignore_errors=True)
        return None
    atexit.register(shutil.rmtree, directory, True)
    os.environ["PATH"] = os.pathsep.join(
        (directory, os.environ.get("PATH", os.defpath))
    )
    return directory


#: The agent CLIs no test process may start from the host.
AGENT_CLIS = ("claude", "codex")
AGENT_CLI_PREFIX = "plumbrule-suite-agent-cli-"
AGENT_CLI_REFUSAL = "PLUMBRULE_SUITE_AGENT_CLI_REFUSED"


class RealAgentCLIRefused(BaseException):
    """A test process tried to start the host's real ``claude`` or ``codex``.

    A ``BaseException`` on purpose: production code that suppresses ``OSError`` or its
    own refusal — as ``close_round``'s readings step suppresses a failed model refresh —
    cannot swallow it, so the test that reached the call fails by name.
    """


def host_agent_clis() -> dict[str, tuple[str, ...]]:
    """Every host ``claude``/``codex`` this process could start, in ``PATH`` order.

    Read before the stand-ins are prepended; a suite stand-in directory is never one.
    Codex's standalone install is reached by absolute path, so it is listed too.
    """

    found: dict[str, list[str]] = {name: [] for name in AGENT_CLIS}
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if not directory or os.path.basename(directory).startswith(AGENT_CLI_PREFIX):
            continue
        for name in AGENT_CLIS:
            candidate = os.path.join(directory, name)
            usable = os.path.isfile(candidate) and os.access(candidate, os.X_OK)
            if usable and candidate not in found[name]:
                found[name].append(candidate)
    codex_home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
    standalone = os.path.join(codex_home, "packages/standalone/current/bin/codex")
    if os.path.isfile(standalone):
        found["codex"].append(standalone)
    return {name: tuple(paths) for name, paths in found.items()}


def install_agent_cli_stand_ins() -> str | None:
    """Shadow ``claude``/``codex`` with refusals and give Claude an empty config dir.

    Children inherit both through the environment, so a tool a test starts as a
    subprocess resolves the stand-in too and reads no host model catalogue. A child
    that inherited the directory keeps it and the ``CLAUDE_CONFIG_DIR`` it was given.
    """

    for entry in os.environ.get("PATH", "").split(os.pathsep):
        name = os.path.basename(entry)
        if name.startswith(AGENT_CLI_PREFIX) and os.path.isdir(entry):
            return entry
    try:
        directory = tempfile.mkdtemp(prefix=AGENT_CLI_PREFIX)
        for name in AGENT_CLIS:
            path = os.path.join(directory, name)
            with open(path, "w", encoding="utf-8") as stream:
                stream.write(
                    f'#!/bin/sh\necho "{AGENT_CLI_REFUSAL}: {name} $*" >&2\nexit 1\n'
                )
            os.chmod(path, 0o755)
        os.mkdir(os.path.join(directory, "claude-config"))
    except OSError:
        return None
    atexit.register(shutil.rmtree, directory, True)
    os.environ["CLAUDE_CONFIG_DIR"] = os.path.join(directory, "claude-config")
    os.environ["PATH"] = os.pathsep.join(
        (directory, os.environ.get("PATH", os.defpath))
    )
    return directory


#: The host CLIs, read before the stand-ins shadow them.
HOST_AGENT_CLIS = host_agent_clis()
_HOST_AGENT_CLI_REALPATHS = frozenset(
    os.path.realpath(path) for paths in HOST_AGENT_CLIS.values() for path in paths
)
_ADMITTED_AGENT_CLIS: set[str] = set()
#: The stand-in directory; installed before the ``git`` shim so ``git`` stays first.
AGENT_CLI_DIRECTORY = install_agent_cli_stand_ins()


def refuse_host_agent_clis() -> None:
    """Raise ``RealAgentCLIRefused`` before this process starts a host agent CLI."""

    original = subprocess.Popen.__init__

    def __init__(self, args, *positional, **options):  # type: ignore[no-untyped-def]
        # `Popen(args, bufsize, executable)`: the third slot names the program too.
        program = options.get("executable", positional[1] if positional[1:] else None)
        if program is None:
            if isinstance(args, (str, bytes, os.PathLike)):
                program = args
                if options.get("shell"):
                    program = (os.fsdecode(args).split() or [""])[0]
            elif args:
                program = args[0]
        program = os.fsdecode(program) if program is not None else ""
        if os.path.basename(program) in AGENT_CLIS:
            if os.sep not in program:
                search = os.pathsep.join(os.get_exec_path(options.get("env")))
                program = shutil.which(program, path=search) or program
            real = os.path.realpath(program)
            if real in _HOST_AGENT_CLI_REALPATHS and real not in _ADMITTED_AGENT_CLIS:
                raise RealAgentCLIRefused(
                    f"{AGENT_CLI_REFUSAL}: a test started the host's {program} ({real}); "
                    "patch the call, or declare a native probe with tests.native_agent_cli"
                )
        original(self, args, *positional, **options)

    subprocess.Popen.__init__ = __init__  # type: ignore[method-assign]


@contextlib.contextmanager
def native_agent_cli(name: str) -> Iterator[str | None]:
    """Admit the host's first ``name`` for one declared native probe; yield it or ``None``."""

    paths = HOST_AGENT_CLIS.get(name, ())
    path = paths[0] if paths else None
    real = os.path.realpath(path) if path else None
    if real is not None:
        _ADMITTED_AGENT_CLIS.add(real)
    try:
        yield path
    finally:
        if real is not None:
            _ADMITTED_AGENT_CLIS.discard(real)


#: The directory this process prepended, or ``None`` when the ambient ``git`` was kept.
GIT_SHIM_DIRECTORY = install_developer_git_on_path()


#: `Popen` options `posix_spawn` cannot honour; a call passing any of them keeps `fork`.
_FORK_ONLY_OPTIONS = frozenset(
    {"close_fds", "cwd", "executable", "pass_fds", "preexec_fn", "process_group"}
    | {"start_new_session", "user", "group", "extra_groups", "umask"}
)


def spawn_git_without_fork() -> bool:
    """Start this process's bare-``git`` children through ``posix_spawn``, not ``fork``.

    CPython forks unless the executable is a path and ``close_fds`` is false (macOS has
    no ``POSIX_SPAWN_CLOSEFROM``), and a fork costs parent CPU in proportion to the
    parent's resident set — measured here at 1.15 ms per ``git`` at 50 MB and 16.5 ms
    at 1.5 GB, against 0.2 ms through ``posix_spawn``
    (`docs/audits/tests-review-report-v4.md#CR-03`).  Only a list argv whose first
    element is exactly ``git``, passing none of ``_FORK_ONLY_OPTIONS``, is changed:
    ``executable`` becomes the ``git`` the call's own ``PATH`` resolves — the program
    ``execvp`` would have run — and ``close_fds`` false.  The argv itself is untouched.
    Every descriptor Python opens is non-inheritable (PEP 446), so the child still
    receives only its standard streams.  Fails soft: off Darwin or without
    ``posix_spawn``, nothing is changed.
    """

    if sys.platform != "darwin" or not getattr(subprocess, "_USE_POSIX_SPAWN", False):
        return False
    original = subprocess.Popen.__init__

    def __init__(self, args, *positional, **options):  # type: ignore[no-untyped-def]
        if (
            not positional
            and isinstance(args, list)
            and args[:1] == ["git"]
            and _FORK_ONLY_OPTIONS.isdisjoint(options)
        ):
            search = os.pathsep.join(os.get_exec_path(options.get("env")))
            resolved = shutil.which("git", path=search)
            if resolved is not None and os.path.isabs(resolved):
                options.update(executable=resolved, close_fds=False)
        original(self, args, *positional, **options)

    subprocess.Popen.__init__ = __init__  # type: ignore[method-assign]
    return True


#: Whether this process's bare-``git`` children start through ``posix_spawn``.
GIT_SPAWN_WITHOUT_FORK = spawn_git_without_fork()
refuse_host_agent_clis()


def isolate_host_gate_lock() -> str | None:
    """Give a suite run that no real gate started a host-gate lock of its own.

    Several modules drive gate launchers in this process — the runner, `gate-run`,
    the dispatcher's integration gates — and each takes `tools/host_gate_lock.py`'s
    host-wide slot pool. Run alone, as a writer's targeted check or any light run, such
    a module must neither wait behind another session's full gate nor delay one,
    nor fail where the host's state directory is not writable. A process whose live
    holder has every slot keeps the real pool, so the whole-tree gate still nests into
    its own hold. Under a smaller hold a test's own whole gate would ask the host for
    the slots it misses and be refused, so that token is dropped, as is one no live
    holder issued. Fails soft: with no writable temporary directory the ambient
    lock stays.
    """

    token = os.environ.get("PLUMBRULE_HOST_GATE_HOLDER")
    if token:
        try:
            from tools.host_gate_lock import _held_by_ancestor, slot_paths

            if all(_held_by_ancestor(path, token) for path in slot_paths()):
                return None
        except Exception:
            return None
        # A smaller hold, or a token whose gate is gone.
        del os.environ["PLUMBRULE_HOST_GATE_HOLDER"]
    try:
        directory = tempfile.mkdtemp(prefix="plumbrule-suite-gate-lock-")
    except OSError:
        return None
    atexit.register(shutil.rmtree, directory, True)
    path = os.path.join(directory, "host-gate.lock")
    os.environ["PLUMBRULE_HOST_GATE_LOCK"] = path
    return path


#: The lock this process uses instead of the host's, or ``None`` under a real holder.
HOST_GATE_LOCK = isolate_host_gate_lock()

#: The artifact layout this process runs in, read once; `tests/artifact_layout.py` hooks
#: every later ``tests.*`` import under ``new`` and hides the selector from children.
ARTIFACT_LAYOUT = install_selected_layout()
