"""What one small repair really changed, and which verified cards stand beside it.

One commit of a wave carries the work of many cards, so "the cards whose commit touched
this file" is nearly every card. The scope starts from the repair instead: the functions
and values it changed, the functions its changed lines call, the history of exactly those
lines since the plan, and the lines elsewhere that use a changed name. A commit of
several cards then counts only for the ones whose own text names the file.

The reading is lexical and holds for any language that indents. Where it recognises no
function it takes the widest enclosing block, and where nothing names a card it takes
them all, so an unread shape makes the list longer, never shorter. The verifier still
answers, in its own words, who uses every changed value (`references/inline-repair.md`).
"""

from __future__ import annotations

import re
import subprocess
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

from tools import report_preflight, round_close
from tools.refusal_route import next_step
from tools.worker_terminal_record import INTEGRATION_BOUNDARY

_CARD = re.compile(r"IMPL-0*(\d+)", re.I)
_HUNK = re.compile(rb"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", re.M)
_NOT_A_NAME = frozenset(
    [
        "if",
        "for",
        "while",
        "switch",
        "catch",
        "with",
        "return",
        "else",
        "do",
        "try",
        "except",
        "elif",
        "until",
        "unless",
        "function",
    ]
)
_FUNCTION = (
    re.compile(r"\b(?:def|function\*?|func|fn|fun)\s+(?:\([^)]*\)\s*)?([\w$]+)"),
    re.compile(
        r"([\w$]+)\s*[=:]\s*(?:async\s+)?(?:function\b|(?:\([^()]*\)|[\w$]+)\s*=>)"
    ),
    re.compile(
        r"^(?!.*=>)\s*(?:[\w<>\[\],.?*&]+\s+)*#?([\w$]+)\s*\([^;]*\)[^;(]*\{\s*$"
    ),
)
_VALUE = re.compile(
    r"^\s*(?:(?:export|default|public|private|protected|static|final|readonly|const|let|var|val)\s+)*"
    r"([A-Za-z_$][\w$]*)\s*(?::[^=]*)?=(?!=)"
)
_LITERAL = re.compile(r"\"([^\"\n]{4,})\"|'([^'\n]{4,})'|`([^`\n]{4,})`")
_CALL = re.compile(r"([A-Za-z_$][\w$]*)\s*\(")
#: A page event names no function anybody calls.
_HANDLER = re.compile(r"on[a-z]+$")
_CLOSERS = (")", "]", "}")


class Scope(NamedTuple):
    """The cards beside a repair, what it changed and where that is used."""

    cards: frozenset[str]
    changed: tuple[str, ...]
    used_in: tuple[str, ...]


def _git(root: Path, *arguments: str, missing: bytes | None = None) -> bytes:
    done = subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, check=False
    )
    if done.returncode and missing is None:
        detail = done.stderr.decode("utf-8", "replace").strip()
        raise round_close.RoundCloseError(
            f"state: git {arguments[0]}: {detail}; {next_step()}"
        )
    return missing if done.returncode and missing is not None else done.stdout


def _lines(root: Path, commit: str, path: str) -> list[str]:
    blob = _git(root, "cat-file", "blob", f"{commit}:{path}", missing=b"")
    return blob.decode("utf-8", "replace").split("\n")


def _indent(line: str) -> int:
    wide = line.expandtabs(4)
    return len(wide) - len(wide.lstrip())


def _function(line: str) -> str | None:
    for shape in _FUNCTION:
        found = shape.search(line)
        if found and found[1] not in _NOT_A_NAME:
            return found[1]
    return None


def _headers(lines: Sequence[str], at: int, bar: int) -> Iterator[tuple[int, str]]:
    """The line numbers (from 0) and texts of the blocks around line ``at``, inside out."""
    closer = ""
    for number in range(min(at, len(lines)) - 1, -1, -1):
        line = lines[number]
        if not line.strip() or _indent(line) >= bar:
            continue
        bar = _indent(line)
        if line.lstrip().startswith(_CLOSERS):  # the opener stands at the same depth
            closer, bar = line.strip(), bar + 1
            continue
        yield number, line.rstrip() + closer
        closer = ""


def _end(lines: Sequence[str], start: int) -> int:
    """The last line (from 0) of the block that line ``start`` opens."""
    last, depth = start, _indent(lines[start])
    for number in range(start + 1, len(lines)):
        line = lines[number]
        if not line.strip():
            continue
        if _indent(line) < depth or (
            _indent(line) == depth and not line.lstrip().startswith(_CLOSERS)
        ):
            break
        last = number
    return last


def _around(
    lines: Sequence[str], at: int, bar: int | None = None
) -> tuple[int, int, str]:
    """First and last line (from 0) of what line ``at`` belongs to, and its name."""
    own = lines[at] if bar is None and at < len(lines) else ""
    if name := _function(own):
        return at, _end(lines, at), name
    outer: tuple[int, str] | None = None
    for number, text in _headers(lines, at, _indent(own) if bar is None else bar):
        if name := _function(text):
            return number, _end(lines, number), name
        outer = number, text
    value = _VALUE.match(outer[1] if outer else own)
    name = value[1] if value else ""
    if outer:
        return outer[0], _end(lines, outer[0]), name
    return max(at - 3, 0), min(at + 3, max(len(lines) - 1, 0)), name


class Change(NamedTuple):
    """What one commit did to one file; line numbers count from 1."""

    regions: set[tuple[int, int]]  # of its parent
    written: set[int]
    names: set[str]
    values: set[str]
    calls: set[str]


def _changes(root: Path, commit: str, path: str) -> Change:
    """What ``commit`` changed in ``path``: the blocks it touched, the names of what it
    changed, the quoted values it took away and the functions its changed lines call."""
    diff = _git(
        root,
        *(
            "diff",
            "-U0",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "--no-renames",
        ),
        *(f"{commit}^", commit, "--", path),
    )
    old, new = _lines(root, f"{commit}^", path), _lines(root, commit, path)
    regions: set[tuple[int, int]] = set()
    own: set[int] = set()
    names: set[str] = set()
    gone: list[str] = []
    come: list[str] = []
    for hunk in _HUNK.finditer(diff):
        start, count, begin, added = (
            int(part) if part is not None else 1 for part in hunk.groups()
        )
        fresh = range(begin - 1, begin - 1 + added)
        taken = range(start - 1, start - 1 + count)
        places = [_around(old, at) for at in taken if old[at].strip()]
        if not count:  # pure addition: what surrounds the place it went into
            text = next((new[at] for at in fresh if new[at].strip()), "")
            places = [_around(old, start, _indent(text))]
        regions |= {(first + 1, last + 1) for first, last, _ in places}
        names |= {name for *_, name in places}
        for first, _, name in (_around(new, at) for at in fresh if new[at].strip()):
            names.add(name)
            own.add(first + 1)
        own |= {at + 1 for at in fresh}
        gone += [old[at] for at in taken]
        come += [new[at] for at in fresh]
    values = {
        next(filter(None, found.groups()))
        for line in gone
        for found in _LITERAL.finditer(line)
    }
    kept = "\n".join(come)
    # `git log -L` counts no line after the last newline.
    size = len(old) - (not old[-1])
    regions = {(first, min(last, size)) for first, last in regions if first <= size}
    names = {name for name in names if name and not _HANDLER.match(name)}
    calls = {name for line in (*gone, *come) for name in _CALL.findall(line)}
    return Change(
        regions,
        own,
        names,
        {value for value in values if value not in kept},
        calls - _NOT_A_NAME - names,
    )


def _writers(
    root: Path, span: Sequence[str], path: str, regions: Iterable[tuple[int, int]]
) -> list[str]:
    """The message of every commit of ``span`` that wrote one of ``regions``."""
    ranges = [f"-L{first},{last}:{path}" for first, last in sorted(regions)]
    if not ranges:
        return []
    shown = _git(root, "log", "-s", "-z", "--format=%B", *ranges, *span)
    return [text for text in shown.decode("utf-8", "replace").split("\0") if text]


def _names_file(text: str, paths: Iterable[str]) -> bool:
    """Whether ``text`` names one of ``paths``: whole, by its last parts, or by folder."""
    names_path = report_preflight._guard().names_path
    for path in paths:
        if names_path(path, text, tails=True):
            return True
        parts = path.split("/")
        folders = [re.escape("/".join(parts[:at])) for at in range(1, len(parts))]
        if folders and re.search(rf"`(?:{'|'.join(folders)})/(?:\*[^`]*)?`", text):
            return True
    return False


def card_texts(guide: str, reports: Iterable[str]) -> dict[int, str]:
    """What the guide and its reports say about each card alone, by card number."""
    said: dict[int, list[str]] = {}
    for text in (guide, *reports):
        for block in re.split(r"(?m)^(?=#{2,3} )", text):
            title = re.match(r"### IMPL-0*(\d+)\b", block)
            if title:
                said.setdefault(int(title[1]), []).append(block)
                continue
            for line in block.splitlines():
                numbers = {int(number) for number in _CARD.findall(line)}
                if len(numbers) == 1:
                    said.setdefault(numbers.pop(), []).append(line)
    return {number: "\n".join(parts) for number, parts in said.items()}


def read(
    root: Path,
    commit: str,
    planned: str,
    files: Mapping[str, Sequence[str]],
    cards: Mapping[int, str],
    texts: Mapping[int, str],
    repaired: int,
) -> Scope:
    """The scope of ``commit`` for the card ``repaired``.

    ``files`` maps each path to every name it had, ``cards`` each number to its ref,
    and ``planned`` is the commit that brought the guide.
    """
    since = ("--not", f"{planned}^@")
    near: set[int] = set()
    tests = report_preflight._guard()._INLINE_TEST_PATH

    def count(messages: Iterable[str], known_as: Sequence[str]) -> None:
        named = {n for n in cards if _names_file(texts.get(n, ""), known_as)}
        for message in messages:
            listed = {int(n) for n in _CARD.findall(message)} & cards.keys()
            # A commit that names no card may have worked for any of them.
            near.update(listed & named or listed or named - {repaired} or cards.keys())

    changes = {path: _changes(root, commit, path) for path in files}
    for path, change in changes.items():
        messages = _writers(root, (f"{commit}^", *since), path, change.regions)
        count(messages, files[path])
    # Nothing reads the names a test defines.
    product = [change for path, change in changes.items() if not tests.search(path)]
    names = {name for change in product for name in change.names}
    values = {value for change in product for value in change.values}
    used: dict[str, set[int]] = {}
    for path, number, _ in (
        *_lines_with(root, commit, names, "-w"),
        *_lines_with(root, commit, values),
    ):
        if path not in changes or number not in changes[path].written:
            used.setdefault(path, set()).add(number)
    # A changed call may break what the called function does for its own card.
    called: dict[str, set[tuple[int, int]]] = {}
    calls = {name for change in product for name in change.calls}
    for path, number, line in _lines_with(root, commit, calls, "-w"):
        if _function(line) in calls and not tests.search(path):
            block = (number, _end(_lines(root, commit, path), number - 1) + 1)
            called.setdefault(path, set()).add(block)
    for path in sorted({*used, *called}):
        places = {(n, n) for n in used.get(path, ())} | called.get(path, set())
        count(_writers(root, (commit, *since), path, places), files.get(path, (path,)))
    return Scope(
        frozenset(cards[number] for number in near),
        tuple(sorted(names | values)),
        tuple(f"{path}:{n}" for path in sorted(used) for n in sorted(used[path])),
    )


def _lines_with(
    root: Path, commit: str, terms: set[str], *flags: str
) -> Iterator[tuple[str, int, str]]:
    """Each product line of ``commit`` holding one of ``terms``: path, number, text."""
    if not terms:
        return
    found = _git(
        root,
        *("grep", "-n", "-z", "-I", "-F", "--full-name", *flags),
        *(part for term in sorted(terms) for part in ("-e", term)),
        *(commit, "--", "."),
        *(f":(exclude){path}" for path in INTEGRATION_BOUNDARY),
        missing=b"",
    ).decode("utf-8", "replace")
    for row in found.split("\n"):
        name, _, rest = row.partition("\0")
        number, _, text = rest.partition("\0")
        if number.isdigit():
            yield name.removeprefix(f"{commit}:"), int(number), text
