"""Narrow, append-only repair of a missing observation target projection.

The ledger stays the only authority. Raw observations and snapshots never change;
Git proves the original state and the optional metadata-only duplicate commit.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, NoReturn

from markdown_it import MarkdownIt

from tools import lifecycle_paths, round_close as close
from tools.refusal_route import next_step

HEADING = "Observation metadata correction"
SCHEMA = "round-close-observation-correction-v1"


def _fail(message: str) -> NoReturn:
    raise close.RoundCloseError("observation-correction: " + message)


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _blob(root: Path, commit: str, path: str) -> bytes:
    candidate = Path(path)
    if candidate.is_absolute() or ".." in candidate.parts:
        _fail("evidence must use a repository-relative path")
    result = subprocess.run(
        ["git", "-C", str(root), "show", f"{commit}:{path}"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        _fail(f"{path} is absent at {commit}")
    return result.stdout


def _rows(text: str) -> dict[int, tuple[str, list[str]]]:
    lines = text.splitlines()
    _, _, found = close._register_rows(
        lines, close.LEDGER_HEADER, step="observation-correction/ledger"
    )
    result = {}
    for position, cells in found:
        number = int(cells[0])
        if number in result or len(cells) != 12:
            _fail("original observations need unique identities and twelve cells")
        result[number] = (lines[position], cells)
    return result


def _snapshot(
    root: Path, ledger: Path, commit: str, row: Sequence[str]
) -> tuple[str, str, dict[str, Any]]:
    number, delivery = int(row[0]), int(row[1])
    path = (
        close.EVIDENCE_ROOT
        / f"round-{delivery}"
        / f"{ledger.stem}-open-refs-{number}.json"
    ).as_posix()
    blob = _blob(root, commit, path)
    file = root / path
    if not file.is_file() or file.read_bytes() != blob:
        _fail(f"original snapshot {path} must remain byte-identical")
    try:
        data = json.loads(blob)
    except (ValueError, UnicodeError) as error:
        raise close.RoundCloseError(
            "observation-correction: invalid snapshot JSON"
        ) from error
    fields = {"schema", "iteration", "delivery_round", "digest", "cardinality", "refs"}
    if (
        not isinstance(data, dict)
        or set(data) != fields
        or data["schema"] != "round-close-open-refs-v1"
        or type(data["iteration"]) is not int
        or data["iteration"] != number
        or type(data["delivery_round"]) is not int
        or data["delivery_round"] != delivery
        or not isinstance(data["refs"], list)
        or any(not isinstance(ref, str) for ref in data["refs"])
    ):
        _fail("snapshot shape or observation identity differs")
    refs = frozenset(close.canonical_ref(ref) for ref in data["refs"])
    if (
        len(refs) != len(data["refs"])
        or type(data["cardinality"]) is not int
        or data["cardinality"] != len(refs)
        or data["digest"] != close.open_set_digest(refs)
        or row[3] != f"`{data['digest']}` · {len(refs)}"
    ):
        _fail("snapshot does not bind its original observation")
    return path, _hash(blob), data


def read(text: str) -> dict[str, Any] | None:
    """Only a visible, top-level, typed Markdown section carries a correction."""
    tokens = MarkdownIt().parse(text)
    records = []
    for index, token in enumerate(tokens):
        if (
            token.type != "heading_open"
            or token.tag != "h2"
            or token.level != 0
            or tokens[index + 1].content != HEADING
        ):
            continue
        fence = tokens[index + 3] if index + 3 < len(tokens) else None
        if fence is None or fence.type != "fence" or fence.info != "json":
            _fail("correction heading must own one JSON evidence record")
        try:
            value = json.loads(fence.content)
        except ValueError as error:
            raise close.RoundCloseError(
                "observation-correction: invalid evidence JSON"
            ) from error
        if not isinstance(value, dict):
            _fail("correction evidence must be an object")
        records.append(value)
    if len(records) > 1:
        _fail("one ledger admits one narrow correction, never correction chains")
    return records[0] if records else None


def _without_provenance(text: str) -> str:
    """Only explanatory observation prose may accompany the original duplicate."""
    return re.sub(
        r"(?m)^## Observation provenance\n.*?(?=^## |\Z)",
        "",
        text,
        flags=re.DOTALL,
    ).strip()


def _provenance(text: str) -> str:
    tokens = MarkdownIt().parse(text)
    sections = []
    for index, token in enumerate(tokens):
        if (
            token.type == "heading_open"
            and token.tag == "h2"
            and token.level == 0
            and tokens[index + 1].content == "Observation provenance"
            and token.map is not None
        ):
            start = token.map[0]
            end = len(text.splitlines())
            for following in tokens[index + 1 :]:
                if (
                    following.type == "heading_open"
                    and following.level == 0
                    and following.tag == "h2"
                    and following.map is not None
                ):
                    end = following.map[0]
                    break
            sections.append("\n".join(text.splitlines()[start:end]).rstrip() + "\n")
    if len(sections) != 1 or not sections[0].split("\n", 1)[1].strip():
        _fail(
            "redundant row needs its original committed Observation provenance evidence"
        )
    body = sections[0].split("\n", 1)[1]
    if any(line.lstrip().startswith("|") for line in body.splitlines()) or any(
        token.type not in {"paragraph_open", "inline", "paragraph_close"}
        for token in MarkdownIt().parse(body)
    ):
        _fail(
            "original Observation provenance must be explanatory prose, never executable or structured cost/measurement evidence"
        )
    return sections[0]


def _authorization(
    native: Path | None,
    message: str | None,
    *,
    ledger: str,
    original: str,
    redundant: str,
    retained: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    from tools import codex_native

    if native is None or not native.is_absolute() or not message:
        _fail(
            "redundant suppression requires --native absolute-path and --message original-user-message-id"
        )
    try:
        records = (
            codex_native.rows(native)
            if retained is None
            else [
                {"type": "session_meta", "payload": retained["session"]},
                retained["message_record"],
            ]
        )
        session = codex_native.meta(records)
    except ValueError as error:
        raise close.RoundCloseError(f"observation-correction: {error}") from error
    found = [
        row
        for row in records
        if row.get("type") == "response_item"
        and isinstance(row.get("payload"), dict)
        and row["payload"].get("id") == message
    ]
    if len(found) != 1 or found[0]["payload"].get("role") != "user":
        _fail("authorization must quote one original native user message")
    parts = found[0]["payload"].get("content")
    if not isinstance(parts, list) or any(
        not isinstance(part, dict)
        or part.get("type") != "input_text"
        or not isinstance(part.get("text"), str)
        for part in parts
    ):
        _fail("operator authorization must contain text only")
    quote = " ".join(part["text"] for part in parts)
    required_quote = (
        f"Authorize observation metadata correction: {ledger}; original {original}; "
        f"redundant {redundant}. I confirm no separate implementation attempt, "
        "measurement, or state change occurred between these observations."
    )
    if " ".join(quote.split()) != required_quote:
        _fail(
            "operator authorization must be this exact explicit declaration naming "
            f"the ledger and both original full commits: {required_quote}"
        )
    return {
        "native": str(native.resolve()),
        "session": {"id": session["id"]},
        "session_sha256": _hash(close.canonical_json({"id": session["id"]}).encode()),
        "message": message,
        "message_record": found[0],
        "message_sha256": _hash(close.canonical_json(found[0]).encode()),
        "quote": quote,
    }


def derive(
    *,
    root: Path,
    ledger: Path,
    iteration: int,
    redundant_iteration: int | None,
    reason: str,
    confirm_no_execution: bool = False,
    native: Path | None = None,
    message: str | None = None,
    _retained_authorization: Mapping[str, Any] | None = None,
    demote: Sequence[str] = (),
    restore: Sequence[str] = (),
) -> dict[str, Any]:
    """Reconstruct correction metadata solely from the observation's first write.

    ``restore`` names held target IVs the committed row omitted: the sibling of
    ``demote``, it adds them to that row's target subset and every later row's,
    and the replay admits it only for an IV it holds as target work.
    """
    if type(iteration) is not int or iteration < 1 or not reason.strip():
        _fail("a positive original iteration and nonempty reason are required")
    root, ledger = root.resolve(), ledger.resolve()
    path = ledger.relative_to(root).as_posix()
    head = close.git(root, "observation-correction/head", "rev-parse", "HEAD")
    commit = close._row_commit(root, head, ledger=path, iteration=iteration)
    blob = _blob(root, commit, path)
    original = _rows(blob.decode())
    if iteration not in original or iteration - 1 not in original:
        _fail("original observation has no immediately preceding observation")
    raw, row = original[iteration]
    prior_raw, prior = original[iteration - 1]
    live = _rows(ledger.read_text())
    if live.get(iteration) != (raw, row) or live.get(iteration - 1) != (
        prior_raw,
        prior,
    ):
        _fail("original observation or predecessor was rewritten")
    named = frozenset(close.canonical_ref(ref) for ref in close._ledger_refs(row[6]))
    demoted = frozenset(close.canonical_ref(ref) for ref in demote)
    restored = frozenset(close.canonical_ref(ref) for ref in restore)
    newly = named - {close.canonical_ref(ref) for ref in close._ledger_refs(prior[6])}
    if demoted and (redundant_iteration is not None or not demoted <= newly):
        _fail("a demotion removes only IVs this observation newly named as targets")
    if any(not ref.rpartition("#")[2].startswith("IV-") for ref in restored):
        _fail(
            "only a held target IV is restored: "
            + ", ".join(sorted(restored))
            + "; "
            + next_step(close.NEXT_CORRECT_OBSERVATION + " --restore <IV ref>")
        )
    if restored and (demoted or redundant_iteration is not None or restored & named):
        _fail(
            "a restoration only adds IVs this observation omitted, alone; "
            + next_step(close.NEXT_CORRECT_OBSERVATION + " --restore <IV ref>")
        )
    if not demoted and not restored and row[6] not in {"**empty**", "none", "—"}:
        _fail(
            "only a completely omitted target subset can be restored; a row that "
            "omitted a held target IV is corrected by correct-observation --restore; "
            + next_step(
                close.NEXT_CORRECT_OBSERVATION.replace("<n>", str(iteration))
                + " --restore <IV ref>"
            )
        )
    deltas = (
        not demoted and not restored and any(close._ledger_refs(row[i]) for i in (4, 5))
    )
    if row[7] != prior[7] or deltas:
        _fail("correction cannot change guide lineage or any measured departure/entry")
    if row[10:] != ["none", "none"]:
        _fail("a gate or terminator cannot be corrected away")
    snapshot_path, snapshot_hash, snapshot = _snapshot(root, ledger, commit, row)
    previous_path, previous_hash, previous = _snapshot(root, ledger, commit, prior)
    targets = frozenset(
        close.canonical_ref(ref) for ref in close._ledger_refs(prior[6])
    )
    opened = frozenset(close.canonical_ref(ref) for ref in snapshot["refs"])
    if demoted:
        targets = named - demoted
    elif restored:
        if not restored <= opened:
            _fail(
                "a restored IV must be in the row's own open set: "
                + ", ".join(sorted(restored - opened))
            )
        targets = named | restored
    elif not targets or previous["refs"] != snapshot["refs"] or not targets <= opened:
        _fail(
            "restoration requires the unchanged original open set and nonempty prior target"
        )
    record: dict[str, Any] = {
        "schema": SCHEMA,
        "iteration": iteration,
        "original_commit": commit,
        "original_ledger_sha256": _hash(blob),
        "original_row_sha256": _hash((raw + "\n").encode()),
        "snapshot": snapshot_path,
        "snapshot_sha256": snapshot_hash,
        "predecessor_snapshot": previous_path,
        "predecessor_snapshot_sha256": previous_hash,
        "target_subset": sorted(targets),
        "reason": reason.strip(),
        "redundant": None,
    }
    if demoted:
        record["demoted"] = sorted(demoted)
    if restored:
        record["restored"] = sorted(restored)
    if redundant_iteration is None:
        return record
    if not confirm_no_execution:
        _fail(
            "redundant suppression requires --confirm-no-execution for no separate attempt, measurement, or state change"
        )
    if type(redundant_iteration) is not int or redundant_iteration != iteration + 1:
        _fail("only the immediately following metadata-only row can be redundant")
    duplicate_commit = close._row_commit(
        root, head, ledger=path, iteration=redundant_iteration
    )
    parents = close.git(
        root,
        "observation-correction/parents",
        "rev-list",
        "--parents",
        "-n",
        "1",
        duplicate_commit,
    ).split()
    if parents != [duplicate_commit, commit]:
        _fail(
            "redundant row must have been committed directly after the original, without another state transition"
        )
    duplicate_blob = _blob(root, duplicate_commit, path)
    duplicate_rows = _rows(duplicate_blob.decode())
    duplicate_raw, duplicate = duplicate_rows[redundant_iteration]
    if live.get(redundant_iteration) != (duplicate_raw, duplicate):
        _fail("redundant original row was rewritten")
    if (
        set(duplicate_rows) != set(original) | {redundant_iteration}
        or any(duplicate_rows[number] != value for number, value in original.items())
        or any(duplicate[index] != row[index] for index in range(1, 12) if index != 6)
        or frozenset(
            close.canonical_ref(ref) for ref in close._ledger_refs(duplicate[6])
        )
        != targets
    ):
        _fail("redundant row changes more than the omitted target metadata")
    duplicate_path, duplicate_hash, duplicate_snapshot = _snapshot(
        root, ledger, duplicate_commit, duplicate
    )
    if {**duplicate_snapshot, "iteration": iteration} != snapshot:
        _fail("redundant snapshot records another measurement")
    changed = close.git(
        root,
        "observation-correction/delta",
        "diff",
        "--name-only",
        "--no-renames",
        commit,
        duplicate_commit,
    ).splitlines()
    if set(changed) != {path, duplicate_path}:
        _fail("redundant commit contains attempt, measurement, or other state evidence")
    before = _without_provenance(blob.decode())
    after = _without_provenance(
        duplicate_blob.decode().replace(duplicate_raw + "\n", "", 1)
    )
    if before != after:
        _fail(
            "redundant commit changes ledger cost or state beyond its row and provenance"
        )
    record["redundant"] = {
        "iteration": redundant_iteration,
        "commit": duplicate_commit,
        "ledger_sha256": _hash(duplicate_blob),
        "row_sha256": _hash((duplicate_raw + "\n").encode()),
        "snapshot": duplicate_path,
        "snapshot_sha256": duplicate_hash,
        "no_execution": {
            "kind": "operator-confirmed-metadata-only",
            "declaration": "No separate implementation attempt, measurement, or state change occurred between these original observations.",
            "from_commit": commit,
            "through_commit": duplicate_commit,
            "original_provenance_sha256": _hash(
                _provenance(duplicate_blob.decode()).encode()
            ),
            "authorization": _authorization(
                native,
                message,
                ledger=path,
                original=commit,
                redundant=duplicate_commit,
                retained=_retained_authorization,
            ),
        },
    }
    return record


def project(
    *,
    root: Path,
    ledger: Path,
    observations: list[dict[str, Any]],
    prospective: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Validate original bytes before projecting effective iterations in memory."""
    recorded = read(ledger.read_text())
    if recorded is not None and prospective is not None:
        _fail("a correction already exists")
    if recorded is not None:
        path = ledger.resolve().relative_to(root.resolve()).as_posix()
        head = close.git(root, "observation-correction/head", "rev-parse", "HEAD")
        for commit, historical_path in close._history(
            root, head, lifecycle_paths.physical_path(root, path)
        ):
            original_record = read(_blob(root, commit, historical_path).decode())
            if original_record is not None:
                if original_record != recorded:
                    _fail("committed correction evidence cannot be rewritten")
                break
    evidence = recorded if recorded is not None else prospective
    if evidence is None:
        return observations
    try:
        redundant = evidence["redundant"]
        authorization = (
            None if redundant is None else redundant["no_execution"]["authorization"]
        )
        rebuilt = derive(
            root=root,
            ledger=ledger,
            iteration=evidence["iteration"],
            redundant_iteration=None if redundant is None else redundant["iteration"],
            reason=evidence["reason"],
            confirm_no_execution=redundant is not None
            and isinstance(redundant.get("no_execution"), dict),
            native=None if authorization is None else Path(authorization["native"]),
            message=None if authorization is None else authorization["message"],
            _retained_authorization=authorization,
            demote=evidence.get("demoted", ()),
            restore=evidence.get("restored", ()),
        )
    except (KeyError, TypeError, AttributeError) as error:
        raise close.RoundCloseError(
            "observation-correction: malformed correction evidence"
        ) from error
    if rebuilt != evidence:
        _fail("retained correction evidence differs from its original Git state")
    skipped = None if redundant is None else redundant["iteration"]
    result: list[dict[str, Any]] = []
    for observation in observations:
        original_iteration = observation["iteration"]
        if original_iteration == skipped:
            continue
        item = {
            **observation,
            "original_iteration": original_iteration,
            "iteration": len(result),
        }
        restored = frozenset(evidence.get("restored", ()))
        if original_iteration == evidence["iteration"]:
            item["target_subset"] = frozenset(evidence["target_subset"])
        elif original_iteration > evidence["iteration"]:
            item["target_subset"] -= frozenset(evidence.get("demoted", ()))
            item["target_subset"] |= restored & item["open_set"]
        if restored and original_iteration == evidence["iteration"]:
            item["restored"] = restored
        result.append(item)
    return result


def append(ledger: Path, record: Mapping[str, Any]) -> None:
    """Append the one typed correction block; original rows keep their bytes."""
    appendix = f"\n## {HEADING}\n\n```json\n{json.dumps(record, indent=2, sort_keys=True)}\n```\n"
    ledger.write_text(ledger.read_text() + appendix)


def correct(
    *,
    root: Path,
    ledger: Path,
    guide: str,
    verification: str,
    iteration: int,
    reason: str,
    redundant_iteration: int | None = None,
    confirm_no_execution: bool = False,
    native: Path | None = None,
    message: str | None = None,
    restore: Sequence[str] = (),
    global_gate_resumption: str | None = None,
) -> dict[str, Any]:
    """Validate ordinary replay before appending one reviewable correction."""
    root, ledger = root.resolve(), ledger.resolve()
    close._committed_text(root, ledger.relative_to(root).as_posix())
    if read(ledger.read_text()) is not None:
        _fail("a correction already exists")
    record = derive(
        root=root,
        ledger=ledger,
        iteration=iteration,
        redundant_iteration=redundant_iteration,
        reason=reason,
        confirm_no_execution=confirm_no_execution,
        native=native,
        message=message,
        restore=restore,
    )
    _, state = close.resume_machine(
        root=root,
        ledger=ledger,
        guide=guide,
        verification=verification,
        global_gate_resumption=global_gate_resumption,
        _prospective_correction=record,
        _replay_committed_scoped=True,
    )
    append(ledger, record)
    return {
        "schema": SCHEMA,
        "ledger": str(ledger),
        "correction": record,
        "state": state,
    }
