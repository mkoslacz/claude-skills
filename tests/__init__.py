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
``references/finding_guard.py``'s ``_ROLE_D2_TRUSTED_GIT_EXECUTABLE`` is an absolute pin
and nothing here reaches it.
"""

import atexit
import os
import shutil
import sys
import tempfile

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


#: The directory this process prepended, or ``None`` when the ambient ``git`` was kept.
GIT_SHIM_DIRECTORY = install_developer_git_on_path()


def isolate_host_gate_lock() -> str | None:
    """Give a suite run that no real gate started a host-gate lock of its own.

    Several modules drive gate launchers in this process — the runner, `gate-run`,
    the dispatcher's integration gates — and each takes `tools/host_gate_lock.py`'s
    host-wide lock. Run alone, as a writer's targeted check or any light run, such
    a module must neither wait behind another session's full gate nor delay one,
    nor fail where the host's state directory is not writable. A process a live
    holder started inherits the holder's token and keeps the real lock, so the
    whole-tree gate still nests into its own hold; a token no live holder issued
    is dropped. Fails soft: with no writable temporary directory the ambient
    lock stays.
    """

    token = os.environ.get("PLUMBRULE_HOST_GATE_HOLDER")
    if token:
        try:
            from tools.host_gate_lock import _held_by_ancestor, lock_path

            if _held_by_ancestor(lock_path(), token):
                return None
        except Exception:
            return None
        # A token no live holder issued: the gate that exported it is gone.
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
